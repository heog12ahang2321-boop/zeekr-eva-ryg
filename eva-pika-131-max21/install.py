"""Install or restore the 131-file EVA Pikachu pack for 0.0.14 on Windows, Python 3.9+."""
import argparse
from binascii import crc_hqx
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import tempfile

HERE = Path(__file__).resolve().parent
BASE = Path("local/emoji")
LIST = Path("EmojiList.json")
MAP = Path("local/EmojiMapList.json")
MAP_SHA256 = "2eb26c543644b1dc97e5dbad5e535a68eda01049344b935bc224853d6b5a32b6"
TEMPERATURE = frozenset(("AlmOverTemp.jpg", "AlmUnderTemp.jpg"))
SAFE = re.compile(r"(?:[A-Za-z0-9_]+\.json|jpg_merge/([A-Za-z0-9_]+)/\1_merged\.dat)")

def digest(data):
    return sha256(data).hexdigest() if data is not None else None

def read(path):
    return path.read_bytes() if path.is_file() else None

def encode(value):
    return json.dumps(value,ensure_ascii=False,separators=(",",":")).encode("utf-8")

def replace(data,path):
    if data is None:
        path.unlink(missing_ok=True)
        return
    path.parent.mkdir(parents=True,exist_ok=True)
    fd,temp=tempfile.mkstemp(prefix=".eva-",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(temp,path)
    finally:
        Path(temp).unlink(missing_ok=True)

@contextmanager
def lock(base):
    guard=base/".eva-swap.lock"
    with guard.open("x"):
        pass
    try:
        yield
    finally:
        guard.unlink(missing_ok=True)

def checked(base, relative):
    p = base / relative
    if p.is_symlink() or p.resolve() != p.absolute():
        raise ValueError(f"Linked resource path: {relative}")
    return p

def check_temperature(key, row, data, *, snapshot=False, restore=False):
    # Temperature alerts are standalone images, never new expression slots.
    if (row is not None and row.get("file") == key
            and type(row.get("type")) is int and row["type"] == 0
            and type(row.get("crc")) is int and data
            and row["crc"] == crc_hqx(data, 0xffff)):
        return
    if snapshot:
        raise ValueError(f"温度提示图备份或清单校验失败，已停止。请核对原备份 {key}")
    if restore:
        raise ValueError(f"设备温度提示图缺失、登记异常或校验失败。已停止还原，请保留备份并核对 {key}")
    raise ValueError(f"设备温度提示图缺失、登记异常或校验失败，已停止安装 {key}。请核对原文件和清单，使用不改温度图的 129 项包。")

def deploy(package,volume,backup,restore=False):
    package,volume,backup=(Path(p).resolve() for p in (package,volume,backup))
    if backup.is_relative_to(volume) or volume.is_relative_to(backup) or package.is_relative_to(volume) or volume.is_relative_to(package) or package.is_relative_to(backup):
        raise ValueError("Choose a separate PC folder for the backup.")
    spec=json.loads(checked(package,"pack.json").read_bytes())
    if spec.get("resource_version") != "0.0.14":
        raise ValueError("Expected an EVA 0.0.14 resource pack.")
    versions=[line.strip() for line in checked(volume,"version.txt").read_text(encoding="utf-8-sig").splitlines()
              if line.strip().startswith("VERSION=")]
    mapping=checked(volume,MAP).read_bytes()
    if not (digest(mapping)==spec["map_sha256"]==MAP_SHA256) or versions != ["VERSION=0.0.14"]:
        raise ValueError("EVA version or expression map differs.")
    rows=json.loads(mapping)["data"]
    allowed={row["name"].lower()+(".json" if row["type"]==0 else "_merged.dat") for row in rows}
    extras={name.lower()+".json" for name in (
        "ActingCute","AirConditioner","Connect","CopilotListenIn","FirstActivation",
        "L00000078","L00000081","LabourDay","MainListenIn","SaxStart","SaxLoop","SaxEnd")}
    extras.add("dragonboatfestival_merged.dat")
    entries = spec["files"]
    if (len(rows) != 116 or len(allowed) != 116 or len(extras) != 13 or allowed & extras
            or not isinstance(entries, dict) or len(entries) != 131
            or not TEMPERATURE.issubset(entries)
            or {Path(k).name.lower() for k in entries if k not in TEMPERATURE} != allowed | extras):
        raise ValueError("Expected 116 mapped expressions, 13 compatible assets and 2 temperature images.")
    allowed |= extras
    base=checked(volume,BASE)
    checked(base,LIST)
    with lock(base):
        original={LIST:(base/LIST).read_bytes()}
        registry=json.loads(original[LIST])
        index={row["file"].lower():row for row in registry["files"]}
        if len(index) != len(registry["files"]):
            raise ValueError("Duplicate names in the current resource list.")
        files={}
        for key,expected in spec["files"].items():
            p=Path(key)
            if key not in TEMPERATURE and (not SAFE.fullmatch(key) or p.name.lower() not in allowed or p==LIST):
                raise ValueError(f"Invalid pack entry {key}")
            checked(base,p)
            data=checked(package,BASE/p).read_bytes()
            if digest(data)!=expected:
                raise ValueError(f"Pack checksum mismatch: {key}")
            files[p]=data
            original[p]=read(base/p)
            row=index.get(p.name.lower())
            if key in TEMPERATURE:
                check_temperature(key, row, original[p], restore=restore)
            elif (row is None)!=(original[p] is None) or (row and row["crc"]!=crc_hqx(original[p],0xffff)):
                raise ValueError(f"Current resource CRC failed: {p}")
        identity=digest((package/"pack.json").read_bytes())
        if not backup.exists():
            if restore:
                raise ValueError("Select the backup created for this pack.")
            backup.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.TemporaryDirectory(dir=backup.parent) as temp:
                stage=Path(temp)/"snapshot"
                stage.mkdir()
                hashes={}
                for p,data in original.items():
                    hashes[p.as_posix()]=digest(data)
                    if data is not None:
                        replace(data,stage/p)
                (stage/"snapshot.json").write_bytes(encode({"pack":identity,"hashes":hashes}))
                os.rename(stage,backup)
        snap=json.loads(checked(backup,"snapshot.json").read_bytes())
        if snap["pack"]!=identity:
            raise ValueError("Select the matching backup folder.")
        saved={p:read(checked(backup,p)) for p in original}
        if any(digest(data)!=snap["hashes"][p.as_posix()] for p,data in saved.items()):
            raise ValueError("Backup checksum failed.")
        prior={r["file"].lower():r for r in json.loads(saved[LIST])["files"]}
        for key in TEMPERATURE:
            check_temperature(key, prior.get(key.lower()), saved[Path(key)], snapshot=True)
        desired={}
        for p,data in files.items():
            if original[p] not in (data,saved[p]):
                raise ValueError(f"Another pack changed {p.name}. Restore it first.")
            desired[p]=saved[p] if restore else data
            name=p.name.lower()
            if restore:
                if name in prior:
                    index[name]=prior[name]
                else:
                    index.pop(name,None)
            else:
                if p.name in TEMPERATURE:
                    index[name] = {**index[name], "crc": crc_hqx(data, 0xffff)}
                else:
                    index[name]={**index.get(name,{"file":p.name,"type":int(p.suffix==".dat")}),
                                 "crc":crc_hqx(data,0xffff)}
        registry["files"]=list(index.values())
        desired[LIST]=saved[LIST] if registry==json.loads(saved[LIST]) else encode(registry)
        if shutil.disk_usage(base).free<sum(len(v or b"") for v in desired.values())+1024*1024:
            raise ValueError("Insufficient free space for the update.")
        changed=[]
        try:
            for p,data in desired.items():
                if original[p]==data:
                    continue
                if read(base/p)!=original[p]:
                    raise ValueError(f"Resource changed during install: {p}")
                replace(data,base/p)
                changed.append(p)
                if read(base/p)!=data:
                    raise IOError(f"Readback failed: {p}")
        except BaseException:
            for p in reversed(changed):
                replace(original[p],base/p)
            raise
    print(f"Verified {len(files)} resources. Backup: {backup}")

if __name__=="__main__":
    from ctypes import windll
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action",choices=["install","restore"])
    parser.add_argument("volume",type=Path)
    parser.add_argument("--backup",type=Path,default=HERE/"backup")
    args=parser.parse_args()
    root=args.volume.resolve()
    if root!=Path(root.anchor) or windll.kernel32.GetDriveTypeW(str(root))!=2:
        parser.error("Select the EVA removable drive root, e.g. H:\\")
    deploy(HERE,root,args.backup,args.action=="restore")
