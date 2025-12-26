import os
import fitz

if __name__ == '__main__':
    filename = r"C:\Users\chuzh\Documents\WXWork\1688850051418694\Cache\File\2025-02\SKM_C36825022415220.pdf"
    pdf = fitz.open(filename)
    name, ext = os.path.splitext(filename)
    if not os.path.exists(name):
        os.mkdir(name)
    for i in range(pdf.page_count):
        page = pdf.load_page(i)
        pix = page.get_pixmap(dpi=96 * 2)
        p = r"%s\%s.png" % (name, i)
        pix.save(p)
        print(p)
    pdf.close()