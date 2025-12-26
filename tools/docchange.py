from docx import Document
from docx.shared import Inches
import os
# from docx.enum.text import


def resize_images_in_doc(doc_path,new_width):
    if os.path.exists(doc_path):
        print("File exists")
    else:
        print("File not found")
    doc = Document(doc_path)
    for shape in doc.inline_shapes:
        # 检查形状是否是图片类型
        if shape.type.value == 3:  # 图片的类型通常是 3

            # 调整图片高度，保持图片宽高比
            if shape.height.inches > 0:  # 防止除以0
                aspect_ratio = shape.height.inches / shape.width.inches
                shape.height = Inches(new_width * aspect_ratio)
            # 调整图片宽度
            shape.width = Inches(new_width)
    doc.save('C:\\Users\\chuzh\\Desktop\\Linux_c.docx')


doc_path = 'C:\\Users\\chuzh\\Desktop\\Linux.docx'  # Word文档路径
new_width = 6.69  # 新的宽度，以英寸为单位
resize_images_in_doc(doc_path, new_width)