"""Default-off isolated systemd OpenFile aggregate sender. No listener or orders."""
from __future__ import annotations

from datetime import datetime, timezone
import http.client
import os
import ssl
import stat
import struct
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from stratex_aggregate_sealed import ReceiptInvalid,load_recipient_public,seal
from stored_aggregate import read_stored_aggregate

RECEIVER_HOST="friday-universe.duckdns.org"
RECEIVER_PATH="/api/internal/v1/stratex/stored-aggregate-receipt"

_CREDENTIAL_DIR="/run/credentials/stratex-sealed-aggregate.service"
_ACL_UNDEFINED_ID=0xFFFFFFFF


def _exact_acl(raw,uid,permissions):
    """Linux ACL mask is the group mode bits, not a broader group grant."""
    if type(raw) is not bytes or len(raw)!=44 or struct.unpack_from("<I",raw)[0]!=2:
        return False
    entries=[struct.unpack_from("<HHI",raw,i) for i in range(4,len(raw),8)]
    return entries==[(1,permissions,_ACL_UNDEFINED_ID),(2,permissions,uid),
                     (4,0,_ACL_UNDEFINED_ID),(16,permissions,_ACL_UNDEFINED_ID),
                     (32,0,_ACL_UNDEFINED_ID)]


def _identity(metadata):
    return (metadata.st_dev,metadata.st_ino,metadata.st_uid,metadata.st_gid,
            metadata.st_mode,metadata.st_nlink,metadata.st_size,metadata.st_mtime_ns)


def _load_systemd_signer_at(directory,expected):
    """Only trusted systemd LoadCredential ACL/mount layout; no generic relaxation."""
    dirfd=fd=None
    try:
        uid=os.geteuid()
        if directory!=expected or uid in (0,1000) or not directory.startswith("/run/credentials/"):
            raise ValueError("unexpected credential directory")
        dirfd=os.open(directory,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
        before_dir=os.fstat(dirfd)
        dir_acl=os.getxattr(dirfd,"system.posix_acl_access")
        if (not stat.S_ISDIR(before_dir.st_mode) or before_dir.st_uid!=0 or before_dir.st_gid!=0
                or stat.S_IMODE(before_dir.st_mode)!=0o550
                or not _exact_acl(dir_acl,uid,5)
                or not os.fstatvfs(dirfd).f_flag & os.ST_RDONLY
                or os.readlink(f"/proc/self/fd/{dirfd}")!=directory):
            raise ValueError("credential directory is not isolated")
        fd=os.open("signer.pem",os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=dirfd)
        before=os.fstat(fd)
        file_acl=os.getxattr(fd,"system.posix_acl_access")
        if (not stat.S_ISREG(before.st_mode) or before.st_uid!=0 or before.st_gid!=0
                or stat.S_IMODE(before.st_mode)!=0o440 or before.st_nlink!=1
                or not 0<before.st_size<=4096 or not _exact_acl(file_acl,uid,4)
                or not os.fstatvfs(fd).f_flag & os.ST_RDONLY
                or os.readlink(f"/proc/self/fd/{fd}")!=directory+"/signer.pem"):
            raise ValueError("credential file is not isolated")
        content=os.read(fd,4097)
        if (len(content)!=before.st_size or _identity(before)!=_identity(os.fstat(fd))
                or _identity(before_dir)!=_identity(os.fstat(dirfd))
                or os.getxattr(fd,"system.posix_acl_access")!=file_acl
                or os.getxattr(dirfd,"system.posix_acl_access")!=dir_acl):
            raise ValueError("credential changed")
        key=serialization.load_pem_private_key(content,password=None)
        if not isinstance(key,Ed25519PrivateKey):
            raise ValueError("incorrect credential type")
        return key
    except Exception:
        raise ReceiptInvalid("KEY_UNAVAILABLE") from None
    finally:
        for item in (fd,dirfd):
            if item is not None:
                os.close(item)


def load_systemd_signer(directory):
    return _load_systemd_signer_at(directory,_CREDENTIAL_DIR)



def publish_once(*,environ=None,reader=None,connection_factory=None,key_loader=None):
    env=os.environ if environ is None else environ
    if env.get("STRATEX_SEALED_AGGREGATE_ENABLED")!="1":
        return "DISABLED"
    conn=None
    try:
        reader=read_stored_aggregate if reader is None else reader
        key_loader=load_systemd_signer if key_loader is None else key_loader
        signer=key_loader(env["CREDENTIALS_DIRECTORY"])
        recipient=load_recipient_public(env["STRATEX_SEALED_RECIPIENT_PUB_B64"])
        data=reader()
        ciphertext=seal(data,signer,recipient,datetime.now(timezone.utc))
        context=ssl.create_default_context()
        if not context.check_hostname or context.verify_mode!=ssl.CERT_REQUIRED:
            return "UNAVAILABLE"
        factory=http.client.HTTPSConnection if connection_factory is None else connection_factory
        # Direct stdlib HTTPS client uses verified hostname, no proxies,
        # redirects, body response/logging or retry. Oneshot unit hard deadline.
        conn=factory(RECEIVER_HOST,port=443,timeout=3.0,context=context)
        conn.request("POST",RECEIVER_PATH,body=ciphertext,
                     headers={"Content-Type":"application/json","Content-Length":str(len(ciphertext))})
        response=conn.getresponse()
        try:
            return "ACKNOWLEDGED" if response.status==204 else "UNAVAILABLE"
        finally:
            response.close()
    except Exception:
        return "UNAVAILABLE"
    finally:
        if conn is not None:
            try:
                conn.close()
            except Exception:
                pass


if __name__=="__main__":
    print(publish_once())  # Fixed status only; never amounts, keys or raw errors.
