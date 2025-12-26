import os
import requests
from requests.exceptions import RequestException

# 配置参数
RAGFLOW_API = "https://ragflow.aecg.com.cn/api/v1"  # RAGflow API地址
API_KEY = "ragflow-EzNmU1ZjEwMGJiODExZjA4Y2NlMDI0Mm"  # 替换为实际API密钥
ROOT_DIR = "C://Users/chuzh/Desktop/工程部测试知识库"  # 本地文档根目录

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}


def create_dataset(folder_name):
    """创建知识库数据集"""
    try:
        response = requests.post(
            f"{RAGFLOW_API}/datasets",
            headers=headers,
            json={"name": folder_name}
        )
        response.raise_for_status()
        return response.json()['data']["id"]
    except RequestException as e:
        print(f"创建数据集失败: {folder_name} | 错误: {str(e)}")
        return None


def upload_and_process_document(dataset_id, file_path):
    """上传单个文档并立即触发解析"""
    try:
        # 上传文档
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f)}
            response = requests.post(
                f"{RAGFLOW_API}/datasets/{dataset_id}/documents",
                headers={"Authorization": headers["Authorization"]},
                files=files
            )
            response.raise_for_status()
            doc_id = response.json()['data'][0]["id"]  # 假设响应中包含文档ID

            if doc_id:
                print(f"已上传: {file_path}")

                # 触发文档解析
                try:
                    parse_response = requests.post(
                        f"{RAGFLOW_API}/datasets/{dataset_id}/chunks",
                        headers=headers,
                        json={"document_ids": [doc_id]}
                    )
                    parse_response.raise_for_status()
                    print(f"已解析: {file_path}")
                except RequestException as e:
                    print(f"解析失败: {file_path} | 错误: {str(e)}")

    except (RequestException, IOError) as e:
        print(f"上传失败: {file_path} | 错误: {str(e)}")


def process_dataset(folder_path):
    """处理单个文件夹数据集"""
    folder_name = os.path.basename(folder_path)

    # 步骤1: 创建数据集
    dataset_id = create_dataset(folder_name)
    if not dataset_id:
        return

    print(f"创建数据集成功: {folder_name} (ID: {dataset_id})")

    # 步骤2: 上传并解析文档
    for filename in os.listdir(folder_path):
        file_path = os.path.join(folder_path, filename)
        if os.path.isfile(file_path):
            upload_and_process_document(dataset_id, file_path)


def main():
    # 遍历根目录下的所有文件夹
    for entry in os.listdir(ROOT_DIR):
        full_path = os.path.join(ROOT_DIR, entry)
        if os.path.isdir(full_path):
            print(f"\n处理文件夹: {entry}")
            process_dataset(full_path)


if __name__ == "__main__":
    main()