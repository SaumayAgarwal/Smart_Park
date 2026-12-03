import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT

BASE_DIR = r"e:\Project\SmartPark\SmartPark"
DOCX_OUT = os.path.join(BASE_DIR, "BookMind_Project_Report.docx")
ASSETS_DIR = os.path.join(BASE_DIR, "report_assets")

GLBAJAJ_LOGO = os.path.join(ASSETS_DIR, "glbajaj_logo.png")
AKTU_LOGO = os.path.join(ASSETS_DIR, "aktu_logo.png")
HEADER_BANNER = os.path.join(ASSETS_DIR, "header_banner.png")

def create_report_docx():
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    doc.styles['Normal'].font.name = 'Times New Roman'
    doc.styles['Normal'].font.size = Pt(10)
    doc.styles['Normal'].font.color.rgb = RGBColor(0, 0, 0)

    def add_p(text, align=WD_ALIGN_PARAGRAPH.JUSTIFY, bold=False, italic=False, size=Pt(10), space_after=Pt(6), space_before=Pt(0)):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = space_before
        p.paragraph_format.space_after = space_after
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.bold = bold
        run.italic = italic
        run.font.size = size
        run.font.name = 'Times New Roman'
        return p

    def add_bullet(text):
        p = doc.add_paragraph(style='List Bullet')
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.15
        run = p.add_run(text)
        run.font.size = Pt(10)
        run.font.name = 'Times New Roman'
        return p

    def add_banner():
        if os.path.exists(HEADER_BANNER):
            doc.add_picture(HEADER_BANNER, width=Inches(6.5))
            add_p("", space_after=Pt(10))

    # COVER PAGE
    add_p("BookMind: AI-Powered Book Discovery and Online Bookstore Platform", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(18), space_after=Pt(12), space_before=Pt(15))
    add_p("Report", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, italic=True, size=Pt(14), space_after=Pt(4))
    add_p("Submitted in partial fulfillment of the requirements for the award of the degree of", 
          align=WD_ALIGN_PARAGRAPH.CENTER, size=Pt(11), space_after=Pt(8))
    add_p("Bachelor of Technology\nin\nComputer Science and Engineering - Artificial Intelligence & Machine Learning", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(11), space_after=Pt(10))
    add_p("by", align=WD_ALIGN_PARAGRAPH.CENTER, size=Pt(11), space_after=Pt(4))
    add_p("Saumay Agrawal (2301921530174)\nDev Singh (2301921530070)\nSajal Pratap Soam (2301921530167)\nShivansh Pandey (2301921530179)", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(11), space_after=Pt(10))
    add_p("under the supervision of", align=WD_ALIGN_PARAGRAPH.CENTER, size=Pt(11), space_after=Pt(4))
    add_p("Mr. Anand Kumar Yadav\nAssistant Professor\nDepartment of Computer Science and Engineering - AI & ML", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(11), space_after=Pt(15))

    if os.path.exists(GLBAJAJ_LOGO):
        p_logo = doc.add_paragraph()
        p_logo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo.paragraph_format.space_after = Pt(4)
        run_logo = p_logo.add_run()
        run_logo.add_picture(GLBAJAJ_LOGO, width=Inches(1.2))

    add_p("G. L. BAJAJ INSTITUTE OF TECHNOLOGY & MANAGEMENT\nGREATER NOIDA, UTTAR PRADESH - 201306", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(10.5), space_after=Pt(2))
    add_p("Affiliated To", align=WD_ALIGN_PARAGRAPH.CENTER, size=Pt(10), space_after=Pt(2))

    if os.path.exists(AKTU_LOGO):
        p_logo2 = doc.add_paragraph()
        p_logo2.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_logo2.paragraph_format.space_after = Pt(4)
        run_logo2 = p_logo2.add_run()
        run_logo2.add_picture(AKTU_LOGO, width=Inches(0.9))

    add_p("DR. A.P.J. ABDUL KALAM TECHNICAL UNIVERSITY\nLUCKNOW, UTTAR PRADESH - 226031", 
          align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(10.5), space_after=Pt(4))
    add_p("2026 – 2027", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(10.5), space_after=Pt(0))
    doc.add_page_break()

    # DECLARATION
    add_banner()
    add_p("Declaration", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15))
    add_p("We declare that this written submission represents our ideas in our own words, and where others' ideas or words have been included, we have adequately cited and referenced the original sources. We also declare that we have adhered to all academic principles of academic honesty and integrity and have not misrepresented or fabricated or falsified any idea/data/fact/source in our submission. We understand that any violation of the above will cause disciplinary action by the Institute and can also evoke penal action from the sources which have thus not been properly cited or from whom proper permission has not been taken when needed.", 
          space_after=Pt(60))

    t_dec = doc.add_table(rows=2, cols=2)
    t_dec.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_data = [
        ("SAUMAY AGRAWAL\nRoll No.: 2301921530174", "DEV SINGH\nRoll No.: 2301921530070"),
        ("SAJAL PRATAP SOAM\nRoll No.: 2301921530167", "SHIVANSH PANDEY\nRoll No.: 2301921530179")
    ]
    for r_idx, (c1, c2) in enumerate(cell_data):
        t_dec.cell(r_idx, 0).paragraphs[0].add_run(c1).bold = True
        t_dec.cell(r_idx, 1).paragraphs[0].add_run(c2).bold = True
        t_dec.cell(r_idx, 0).paragraphs[0].paragraph_format.space_after = Pt(20)
        t_dec.cell(r_idx, 1).paragraphs[0].paragraph_format.space_after = Pt(20)
    doc.add_page_break()

    # CERTIFICATE
    add_banner()
    add_p("Certificate", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15))
    add_p("This is to certify that the dissertation work entitled “BookMind: AI-Powered Book Discovery and Online Bookstore Platform” is a bonafide record of the work carried out by “Saumay Agrawal (2301921530174), Dev Singh (2301921530070), Sajal Pratap Soam (2301921530167), Shivansh Pandey (2301921530179)”, submitted to the department of “Computer Science and Engineering - AI & ML”, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering - AI & ML at the G L Bajaj Institute of Technology & Management during the academic year 2026-2027.",
          space_after=Pt(80))

    t_cert = doc.add_table(rows=1, cols=2)
    t_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0 = t_cert.cell(0, 0).paragraphs[0]
    c0.add_run("Supervisor\n\n\n\nMr. Anand Kumar Yadav\nAssistant Professor\nDepartment of CSE - AI & ML\nG. L. Bajaj Institute of Technology & Management")
    c1 = t_cert.cell(0, 1).paragraphs[0]
    c1.add_run("Head of the Department\n\n\n\nDr. Anurag Mishra\nHOD of CSE - AI & ML\nDepartment of CSE - AI & ML\nG. L. Bajaj Institute of Technology & Management")
    doc.add_page_break()

    # ACKNOWLEDGMENT
    add_banner()
    add_p("Acknowledgment", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15))
    add_p("We express our sincere gratitude and indebtedness to our respected guide, Mr. Anand Kumar Yadav, Assistant Professor, Department of Computer Science & Engineering - AI & ML, G. L. Bajaj; thank you for providing us with much-needed support and guidance to undertake this project work. His timely help and invaluable suggestions paved the way for the project to be of respectable quality and insight. To all the faculty and office staff of the Department of Computer Science & Engineering - AI & ML, G. L. Bajaj, we extend our deepest gratitude for their unrelenting support throughout the course of this project and degree study.",
          space_after=Pt(60))

    t_ack = doc.add_table(rows=2, cols=2)
    t_ack.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_idx, (c1, c2) in enumerate(cell_data):
        t_ack.cell(r_idx, 0).paragraphs[0].add_run(c1).bold = True
        t_ack.cell(r_idx, 1).paragraphs[0].add_run(c2).bold = True
        t_ack.cell(r_idx, 0).paragraphs[0].paragraph_format.space_after = Pt(20)
        t_ack.cell(r_idx, 1).paragraphs[0].paragraph_format.space_after = Pt(20)
    doc.add_page_break()

    # ABSTRACT
    add_p("Abstract", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15), space_before=Pt(10))
    add_p("BookMind is an AI-powered book discovery and online bookstore web application designed to improve the way readers search for, discover, and purchase books. The application combines a digital book catalogue and e-commerce functionality with the concept of an intelligent book recommendation assistant.")
    add_p("The frontend is developed using React and Vite, with Tailwind CSS for styling and React Router for navigation between pages. React Context is used to manage shared application state, including shopping cart and wishlist data. The backend is developed using Java and Spring Boot, with MySQL intended to provide persistent data storage. Spring Data JPA and Hibernate support the object-relational mapping between Java entities and database tables.")
    add_p("The application is designed to provide book browsing, book detail pages, cart management, wishlist management, checkout form validation, order confirmation, and order-related navigation. An AI book advisor is included in the project concept to help users discover books according to their interests and reading requirements.")
    add_p("BookMind aims to provide an accessible, user-friendly, and visually appealing digital reading marketplace. Its modular architecture also provides a foundation for future improvements such as personalized recommendations, secure authentication, integrated online payments, and more advanced AI-based discovery features.")
    add_p("Keywords: Book Discovery, Online Bookstore, Spring Boot, React, Vite, Tailwind CSS, AI Book Advisor, Hibernate, JPA, E-Commerce.", bold=True, space_before=Pt(8))
    doc.add_page_break()

    # Save initial DOCX
    doc.save(DOCX_OUT)
    print("Successfully built BookMind_Project_Report.docx!")

if __name__ == '__main__':
    create_report_docx()
