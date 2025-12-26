import os
import subprocess

# 配置参数
CERT_FILE = "D:\\csp.pfx"  # 证书文件路径
CERT_PASSWORD = "nalong"  # 证书密码
TIMESTAMP_URL = "http://timestamp.digicert.com"  # 时间戳服务器
DLL_FOLDER = "D:\\NLSoft\\Monitor\\Monitor DMS"  # 要签名的 DLL 所在目录
SIGNTOOL_PATH = "D:\\Windows Kits\\10\\bin\\10.0.22000.0\\x86\\signtool.exe"  # signtool.exe 的路径，如果不在 PATH 中，需指定完整路径，例如 "C:\\Program Files (x86)\\Windows Kits\\10\\bin\\10.0.22621.0\\x86\\signtool.exe"


def is_signed(dll_path):
    """检查 DLL 文件是否已经签名"""
    if not os.path.exists(dll_path):
        print(f"文件不存在: {dll_path}")
        return False

    cmd = [
        SIGNTOOL_PATH, "verify",
        "/pa",  # 验证 Authenticode 签名
        dll_path
    ]

    try:
        # 执行验证命令，捕获输出
        result = subprocess.run(cmd, capture_output=True, text=True)
        if result.returncode == 0:
            print(f"{dll_path} 已签名")
            return True
        else:
            print(f"{dll_path} 未签名或签名无效")
            return False
    except FileNotFoundError:
        print(f"未找到 signtool.exe，请检查路径: {SIGNTOOL_PATH}")
        return False


def sign_dll(dll_path):
    """为单个 DLL 文件签名"""
    cmd = [
        SIGNTOOL_PATH, "sign",
        "/f", CERT_FILE,  # 证书文件
        "/p", CERT_PASSWORD,  # 证书密码
        "/fd", "SHA256",  # 使用 SHA256 哈希算法
        "/t", TIMESTAMP_URL,  # 时间戳服务器
        dll_path  # DLL 文件路径
    ]

    try:
        # 执行签名命令，捕获输出和错误
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"成功签名: {dll_path}")
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"签名失败: {dll_path}")
        print(f"错误代码: {e.returncode}")
        print(f"错误输出: {e.stderr}")


def sign_all_dlls_in_folder(folder_path):
    """递归遍历目录并签名所有未签名的 DLL 文件"""
    for root, dirs, files in os.walk(folder_path):
        for file in files:
            if file.lower().endswith(".dll"):  # 检查文件是否为 DLL
                dll_path = os.path.join(root, file)
                if not is_signed(dll_path):  # 仅对未签名的 DLL 执行签名
                    sign_dll(dll_path)
                else:
                    print(f"跳过已签名的文件: {dll_path}")


if __name__ == "__main__":
    # 确保目标目录存在
    if not os.path.exists(DLL_FOLDER):
        print(f"目录 {DLL_FOLDER} 不存在！")
    else:
        print(f"开始处理目录 {DLL_FOLDER} 中的所有 DLL 文件...")
        sign_all_dlls_in_folder(DLL_FOLDER)
        print("签名过程完成！")