"""Ket noi CVAT cho LVL (FID-006 v1.2 §3.3, Andy #311 / #312): dung CVAT CHUNG cua may (http://localhost:8080) trong
ORGANIZATION RIENG `linevue` — khong dung toi task / project ngoai org nay. Tai khoan doc tu bien moi truong
LVL_CVAT_USER / LVL_CVAT_PASS / LVL_CVAT_ORG (Andy tu dat; neu tien trinh chua co thi doc o muc User cua Windows).
Khong ghi / in mat khau. Moi lan dung ghi phien ban server (CVAT doi phien ban -> phat hien duoc)."""
import os

HOST = os.environ.get("LVL_CVAT_HOST", "http://localhost:8080")


def _env(name):
    v = os.environ.get(name)
    if not v and os.name == "nt":                     # bien dat muc User sau khi tien trinh da mo
        import winreg
        try:
            with winreg.OpenKey(winreg.HOME_KEY if hasattr(winreg, "HOME_KEY") else winreg.HKEY_CURRENT_USER, "Environment") as k:
                v = winreg.QueryValueEx(k, name)[0]
        except OSError:
            v = None
    if not v:
        raise SystemExit(f"thieu bien moi truong {name} (Andy dat: LVL_CVAT_USER / LVL_CVAT_PASS / LVL_CVAT_ORG)")
    return v


def connect():
    """Tra (client, org_slug, server_version). Client da dat org -> moi thao tac nam trong org do."""
    from cvat_sdk import make_client
    c = make_client(HOST, credentials=(_env("LVL_CVAT_USER"), _env("LVL_CVAT_PASS")))
    org = _env("LVL_CVAT_ORG")
    c.organization_slug = org
    about = c.api_client.server_api.retrieve_about()[0]
    return c, org, about.version


if __name__ == "__main__":
    cl, org, ver = connect()
    print({"host": HOST, "org": org, "server_version": ver, "user": cl.api_client.users_api.retrieve_self()[0].username,
           "projects_in_org": [p.name for p in cl.projects.list()]})
