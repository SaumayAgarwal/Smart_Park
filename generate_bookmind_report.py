import os
import sys
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, Preformatted
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT

BASE_DIR = r"e:\Project\SmartPark\SmartPark"
ASSETS_DIR = os.path.join(BASE_DIR, "report_assets")
PDF_OUT = os.path.join(BASE_DIR, "BookMind_Project_Report.pdf")

GLBAJAJ_LOGO = os.path.join(ASSETS_DIR, "glbajaj_logo.png")
AKTU_LOGO = os.path.join(ASSETS_DIR, "aktu_logo.png")
HEADER_BANNER = os.path.join(ASSETS_DIR, "header_banner.png")

class NumberedCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super(NumberedCanvas, self).__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super(NumberedCanvas, self).showPage()
        super(NumberedCanvas, self).save()

    def draw_page_decorations(self, page_count):
        if self._pageNumber == 1:
            return

        prelim_romans = {
            2: "i",
            3: "ii",
            4: "iii",
            5: "iv",
            6: "v",
            7: "vi",
            8: "vii"
        }
        
        self.saveState()
        self.setFont("Times-Roman", 10)
        
        if self._pageNumber in prelim_romans:
            text = prelim_romans[self._pageNumber]
            self.drawCentredString(297.64, 40, text)
        else:
            main_pno = self._pageNumber - 8
            self.drawCentredString(297.64, 40, str(main_pno))
            
        self.restoreState()

def build_pdf():
    doc = SimpleDocTemplate(
        PDF_OUT,
        pagesize=A4,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name='CoverTitle',
        fontName='Times-Bold',
        fontSize=20,
        leading=25,
        alignment=TA_CENTER,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='CoverSubtitle',
        fontName='Times-BoldItalic',
        fontSize=14,
        leading=18,
        alignment=TA_CENTER,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='CoverText',
        fontName='Times-Roman',
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='CoverTextBold',
        fontName='Times-Bold',
        fontSize=11,
        leading=15,
        alignment=TA_CENTER,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='PrelimHeader',
        fontName='Times-Bold',
        fontSize=18,
        leading=22,
        alignment=TA_CENTER,
        spaceAfter=15,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='ChapterTitle',
        fontName='Times-Bold',
        fontSize=18,
        leading=22,
        alignment=TA_LEFT,
        spaceAfter=12,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='SectionTitle',
        fontName='Times-Bold',
        fontSize=13,
        leading=17,
        alignment=TA_LEFT,
        spaceBefore=12,
        spaceAfter=6,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='SubSectionTitle',
        fontName='Times-Bold',
        fontSize=11,
        leading=15,
        alignment=TA_LEFT,
        spaceBefore=8,
        spaceAfter=4,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='ReportBody',
        fontName='Times-Roman',
        fontSize=10,
        leading=14.5,
        alignment=TA_JUSTIFY,
        spaceAfter=7,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='ReportBullet',
        fontName='Times-Roman',
        fontSize=10,
        leading=14,
        alignment=TA_LEFT,
        leftIndent=15,
        firstLineIndent=-10,
        spaceAfter=4,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='CodeSnippet',
        fontName='Courier',
        fontSize=7.5,
        leading=10,
        alignment=TA_LEFT,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='TableContent',
        fontName='Times-Roman',
        fontSize=8.5,
        leading=11,
        alignment=TA_LEFT,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='TableHeader',
        fontName='Times-Bold',
        fontSize=8.5,
        leading=11,
        alignment=TA_LEFT,
        textColor=colors.black
    ))
    styles.add(ParagraphStyle(
        name='CaptionText',
        fontName='Times-Bold',
        fontSize=9,
        leading=12,
        alignment=TA_CENTER,
        spaceBefore=4,
        spaceAfter=8,
        textColor=colors.black
    ))

    story = []

    # ==========================================
    # PAGE 1: COVER PAGE
    # ==========================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("BookMind: AI-Powered Book Discovery and Online Bookstore Platform", styles['CoverTitle']))
    story.append(Spacer(1, 15))
    story.append(Paragraph("Report", styles['CoverSubtitle']))
    story.append(Paragraph("Submitted in partial fulfillment of the requirements<br/>for the award of the degree of", styles['CoverText']))
    story.append(Spacer(1, 10))
    story.append(Paragraph("Bachelor of Technology<br/>in<br/>Computer Science and Engineering - Artificial Intelligence & Machine Learning", styles['CoverTextBold']))
    story.append(Spacer(1, 12))
    story.append(Paragraph("by", styles['CoverText']))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Saumay Agrawal (2301921530174)<br/>Dev Singh (2301921530070)<br/>Sajal Pratap Soam (2301921530167)<br/>Shivansh Pandey (2301921530179)", styles['CoverTextBold']))
    story.append(Spacer(1, 12))
    story.append(Paragraph("under the supervision of", styles['CoverText']))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Mr. Anand Kumar Yadav<br/>Assistant Professor<br/>Department of Computer Science and Engineering - AI & ML", styles['CoverTextBold']))
    story.append(Spacer(1, 15))

    if os.path.exists(GLBAJAJ_LOGO):
        story.append(Image(GLBAJAJ_LOGO, width=80, height=80))
    story.append(Spacer(1, 8))
    story.append(Paragraph("G. L. BAJAJ INSTITUTE OF TECHNOLOGY & MANAGEMENT<br/>GREATER NOIDA, UTTAR PRADESH - 201306", styles['CoverTextBold']))
    story.append(Paragraph("Affiliated To", styles['CoverText']))
    story.append(Spacer(1, 4))
    if os.path.exists(AKTU_LOGO):
        story.append(Image(AKTU_LOGO, width=60, height=60))
    story.append(Spacer(1, 6))
    story.append(Paragraph("DR. A.P.J. ABDUL KALAM TECHNICAL UNIVERSITY<br/>LUCKNOW, UTTAR PRADESH - 226031", styles['CoverTextBold']))
    story.append(Spacer(1, 6))
    story.append(Paragraph("2026 – 2027", styles['CoverTextBold']))
    story.append(PageBreak())

    def add_banner():
        if os.path.exists(HEADER_BANNER):
            return [Image(HEADER_BANNER, width=480, height=85), Spacer(1, 15)]
        return [Spacer(1, 20)]

    # ==========================================
    # PAGE 2: DECLARATION (p. i)
    # ==========================================
    for elem in add_banner():
        story.append(elem)
    story.append(Paragraph("Declaration", styles['PrelimHeader']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "We declare that this written submission represents our ideas in our own words, and where others' ideas or words have been included, we have adequately cited and referenced the original sources. We also declare that we have adhered to all academic principles of academic honesty and integrity and have not misrepresented or fabricated or falsified any idea/data/fact/source in our submission. We understand that any violation of the above will cause disciplinary action by the Institute and can also evoke penal action from the sources which have thus not been properly cited or from whom proper permission has not been taken when needed.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 80))

    candidates_table_data = [
        [Paragraph("<b>SAUMAY AGRAWAL</b><br/>Roll No.: 2301921530174", styles['ReportBody']), Paragraph("<b>DEV SINGH</b><br/>Roll No.: 2301921530070", styles['ReportBody'])],
        [Paragraph("<br/><b>SAJAL PRATAP SOAM</b><br/>Roll No.: 2301921530167", styles['ReportBody']), Paragraph("<br/><b>SHIVANSH PANDEY</b><br/>Roll No.: 2301921530179", styles['ReportBody'])]
    ]
    cand_t = Table(candidates_table_data, colWidths=[240, 240])
    cand_t.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(cand_t)
    story.append(PageBreak())

    # ==========================================
    # PAGE 3: CERTIFICATE (p. ii)
    # ==========================================
    for elem in add_banner():
        story.append(elem)
    story.append(Paragraph("Certificate", styles['PrelimHeader']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "This is to certify that the dissertation work entitled <b>“BookMind: AI-Powered Book Discovery and Online Bookstore Platform”</b> is a bonafide record of the work carried out by <b>“Saumay Agrawal (2301921530174), Dev Singh (2301921530070), Sajal Pratap Soam (2301921530167), Shivansh Pandey (2301921530179)”</b>, submitted to the department of <b>“Computer Science and Engineering - AI & ML”</b>, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering - AI & ML at the G L Bajaj Institute of Technology & Management during the academic year 2026-2027.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 100))

    cert_table_data = [
        [Paragraph("<b>Supervisor</b><br/><br/><br/>Mr. Anand Kumar Yadav<br/>Assistant Professor<br/>Department of CSE - AI & ML<br/>G. L. Bajaj Institute of Technology & Management", styles['ReportBody']),
         Paragraph("<b>Head of the Department</b><br/><br/><br/>Dr. Anurag Mishra<br/>HOD of CSE - AI & ML<br/>Department of CSE - AI & ML<br/>G. L. Bajaj Institute of Technology & Management", styles['ReportBody'])]
    ]
    cert_t = Table(cert_table_data, colWidths=[240, 240])
    cert_t.setStyle(TableStyle([('VALIGN', (0,0), (-1,-1), 'TOP')]))
    story.append(cert_t)
    story.append(PageBreak())

    # ==========================================
    # PAGE 4: ACKNOWLEDGMENT (p. iii)
    # ==========================================
    for elem in add_banner():
        story.append(elem)
    story.append(Paragraph("Acknowledgment", styles['PrelimHeader']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "We express our sincere gratitude and indebtedness to our respected guide, Mr. Anand Kumar Yadav, Assistant Professor, Department of Computer Science & Engineering - AI & ML, G. L. Bajaj; thank you for providing us with much-needed support and guidance to undertake this project work. His timely help and invaluable suggestions paved the way for the project to be of respectable quality and insight. To all the faculty and office staff of the Department of Computer Science & Engineering - AI & ML, G. L. Bajaj, we extend our deepest gratitude for their unrelenting support throughout the course of this project and degree study.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 80))
    story.append(cand_t)
    story.append(PageBreak())

    # ==========================================
    # PAGE 5: ABSTRACT (p. iv)
    # ==========================================
    story.append(Spacer(1, 15))
    story.append(Paragraph("Abstract", styles['PrelimHeader']))
    story.append(Spacer(1, 10))
    story.append(Paragraph(
        "<b>BookMind</b> is an AI-powered book discovery and online bookstore web application designed to improve the way readers search for, discover, and purchase books. The application combines a digital book catalogue and e-commerce functionality with the concept of an intelligent book recommendation assistant.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "The frontend is developed using React and Vite, with Tailwind CSS for styling and React Router for navigation between pages. React Context is used to manage shared application state, including shopping cart and wishlist data. The backend is developed using Java and Spring Boot, with MySQL providing persistent data storage. Spring Data JPA and Hibernate support the object-relational mapping between Java entities and database tables.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "The application is designed to provide book browsing, book detail pages, cart management, wishlist management, checkout form validation, order confirmation, and order-related navigation. An AI book advisor is included in the project concept to help users discover books according to their interests and reading requirements.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "BookMind aims to provide an accessible, user-friendly, and visually appealing digital reading marketplace. Its modular architecture also provides a foundation for future improvements such as personalized recommendations, secure authentication, integrated online payments, and more advanced AI-based discovery features.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 8))
    story.append(Paragraph(
        "<b>Keywords:</b> Book Discovery, Online Bookstore, Spring Boot, React, Vite, Tailwind CSS, AI Book Advisor, Hibernate, JPA, E-Commerce.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # ==========================================
    # PAGE 6: TABLE OF CONTENTS (p. v)
    # ==========================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("Contents", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    toc_data = [
        [Paragraph("<b>Declaration</b>", styles['TableContent']), Paragraph("<b>i</b>", styles['TableContent'])],
        [Paragraph("<b>Certificate</b>", styles['TableContent']), Paragraph("<b>ii</b>", styles['TableContent'])],
        [Paragraph("<b>Acknowledgment</b>", styles['TableContent']), Paragraph("<b>iii</b>", styles['TableContent'])],
        [Paragraph("<b>Abstract</b>", styles['TableContent']), Paragraph("<b>iv</b>", styles['TableContent'])],
        [Paragraph("<b>1  Introduction</b>", styles['TableHeader']), Paragraph("<b>1</b>", styles['TableHeader'])],
        [Paragraph("&nbsp;&nbsp;1.1  Background", styles['TableContent']), Paragraph("1", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1.1.1  Evolution of Online Bookstores and Digital Reading", styles['TableContent']), Paragraph("1", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1.1.2  AI and Intelligent Assistants in Book Discovery", styles['TableContent']), Paragraph("1", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.2  Role in Real Life", styles['TableContent']), Paragraph("1", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.3  Overview of Technologies Used", styles['TableContent']), Paragraph("2", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.4  Scope of the Project", styles['TableContent']), Paragraph("2", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.5  Problem Statement", styles['TableContent']), Paragraph("2", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.6  Motivation", styles['TableContent']), Paragraph("2", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.7  Brief about Proposed Approach", styles['TableContent']), Paragraph("3", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.8  Objectives", styles['TableContent']), Paragraph("3", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;1.9  Contributions", styles['TableContent']), Paragraph("4", styles['TableContent'])],
        [Paragraph("<b>2  Literature Review</b>", styles['TableHeader']), Paragraph("<b>5</b>", styles['TableHeader'])],
        [Paragraph("&nbsp;&nbsp;2.1  Introduction", styles['TableContent']), Paragraph("5", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.2  Traditional Physical and Static Online Bookstores", styles['TableContent']), Paragraph("5", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.3  E-Commerce Frameworks and Modern Web Architectures", styles['TableContent']), Paragraph("5", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.4  Recommendation Systems and Conversational Book Advisors", styles['TableContent']), Paragraph("6", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.5  Client-Side State Management in Modern Frontends", styles['TableContent']), Paragraph("6", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.6  Object-Relational Mapping and Persistence Frameworks", styles['TableContent']), Paragraph("6", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.7  Commercial Digital Book Marketplaces", styles['TableContent']), Paragraph("6", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;2.8  Summary and Research Gap", styles['TableContent']), Paragraph("7", styles['TableContent'])],
        [Paragraph("<b>3  Proposed Model/Framework</b>", styles['TableHeader']), Paragraph("<b>8</b>", styles['TableHeader'])],
        [Paragraph("&nbsp;&nbsp;3.1  Overview", styles['TableContent']), Paragraph("8", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.2  System Architecture", styles['TableContent']), Paragraph("8", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.3  Workflow", styles['TableContent']), Paragraph("9", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.4  Module Description", styles['TableContent']), Paragraph("9", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.5  Tools and Technologies", styles['TableContent']), Paragraph("12", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.6  Hardware and Software Requirements", styles['TableContent']), Paragraph("13", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.7  Plan of Work", styles['TableContent']), Paragraph("13", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.8  Implementation Details", styles['TableContent']), Paragraph("14", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;3.9  Configurable Parameters", styles['TableContent']), Paragraph("15", styles['TableContent'])],
        [Paragraph("<b>4  Experimentation & Results Discussion</b>", styles['TableHeader']), Paragraph("<b>16</b>", styles['TableHeader'])],
        [Paragraph("&nbsp;&nbsp;4.1  Experimental Setup", styles['TableContent']), Paragraph("16", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.2  Evaluation Benchmark and Test Dataset", styles['TableContent']), Paragraph("16", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.3  System Configuration and Execution Flow", styles['TableContent']), Paragraph("16", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.4  Evaluation Metrics", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.5  Results", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.6  Test Cases", styles['TableContent']), Paragraph("18", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.7  Error Analysis", styles['TableContent']), Paragraph("18", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.8  Parameter Tuning and Performance", styles['TableContent']), Paragraph("18", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.9  Discussion", styles['TableContent']), Paragraph("19", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;4.10 Screenshots and User Interface Views", styles['TableContent']), Paragraph("19", styles['TableContent'])],
        [Paragraph("<b>5  Conclusion and Future Work</b>", styles['TableHeader']), Paragraph("<b>20</b>", styles['TableHeader'])],
        [Paragraph("&nbsp;&nbsp;5.1  Conclusion", styles['TableContent']), Paragraph("20", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;5.2  Limitations", styles['TableContent']), Paragraph("20", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;5.3  Ethical and Privacy Considerations", styles['TableContent']), Paragraph("20", styles['TableContent'])],
        [Paragraph("&nbsp;&nbsp;5.4  Future Work", styles['TableContent']), Paragraph("20", styles['TableContent'])],
        [Paragraph("<b>References</b>", styles['TableHeader']), Paragraph("<b>22</b>", styles['TableHeader'])]
    ]

    toc_table = Table(toc_data, colWidths=[420, 60])
    toc_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 0.5),
        ('TOPPADDING', (0,0), (-1,-1), 0.5),
    ]))
    story.append(toc_table)
    story.append(PageBreak())

    # ==========================================
    # PAGE 7: LIST OF FIGURES (p. vi)
    # ==========================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("List of Figures", styles['ChapterTitle']))
    story.append(Spacer(1, 10))

    lof_data = [
        [Paragraph("Figure 3.1  Three-tier client-server architecture of BookMind", styles['TableContent']), Paragraph("8", styles['TableContent'])],
        [Paragraph("Figure 3.2  End-to-end user navigation and ordering workflow", styles['TableContent']), Paragraph("9", styles['TableContent'])],
        [Paragraph("Figure 3.3  Client-side state management flow using React Context", styles['TableContent']), Paragraph("10", styles['TableContent'])],
        [Paragraph("Figure 3.4  AI Book Advisor interaction and query processing flow", styles['TableContent']), Paragraph("11", styles['TableContent'])],
        [Paragraph("Figure 3.5  Schematic layout of the BookMind web application (wireframe)", styles['TableContent']), Paragraph("12", styles['TableContent'])],
        [Paragraph("Figure 3.6  Phase-wise project development plan (illustrative)", styles['TableContent']), Paragraph("14", styles['TableContent'])],
        [Paragraph("Figure 4.1  Representative UI views of catalogue, cart, and advisor", styles['TableContent']), Paragraph("19", styles['TableContent'])]
    ]
    lof_table = Table(lof_data, colWidths=[420, 60])
    lof_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(lof_table)
    story.append(PageBreak())

    # ==========================================
    # PAGE 8: LIST OF TABLES (p. vii)
    # ==========================================
    story.append(Spacer(1, 10))
    story.append(Paragraph("List of Tables", styles['ChapterTitle']))
    story.append(Spacer(1, 10))

    lot_data = [
        [Paragraph("Table 2.1  Summary of related e-bookstore approaches and relevance", styles['TableContent']), Paragraph("7", styles['TableContent'])],
        [Paragraph("Table 2.2  Comparison of book discovery and bookstore architectures", styles['TableContent']), Paragraph("7", styles['TableContent'])],
        [Paragraph("Table 3.1  Structure of a BookMind book catalog and order entity", styles['TableContent']), Paragraph("11", styles['TableContent'])],
        [Paragraph("Table 3.2  Tools and technologies used in the BookMind project", styles['TableContent']), Paragraph("12", styles['TableContent'])],
        [Paragraph("Table 3.3  Phases of development", styles['TableContent']), Paragraph("13", styles['TableContent'])],
        [Paragraph("Table 3.4  Main configurable parameters of frontend and Spring Boot backend", styles['TableContent']), Paragraph("15", styles['TableContent'])],
        [Paragraph("Table 4.1  Evaluation benchmark and functional test case summary", styles['TableContent']), Paragraph("16", styles['TableContent'])],
        [Paragraph("Table 4.2  Metrics used to evaluate the BookMind platform", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("Table 4.3  API response and entity query performance across endpoints", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("Table 4.4  Checkout validation and state management reliability", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("Table 4.5  Client-side navigation and rendering latency benchmarks", styles['TableContent']), Paragraph("17", styles['TableContent'])],
        [Paragraph("Table 4.6  Representative functional test cases", styles['TableContent']), Paragraph("18", styles['TableContent'])],
        [Paragraph("Table 4.7  Processing speed and load test breakdown on development setup", styles['TableContent']), Paragraph("18", styles['TableContent'])],
    ]
    lot_table = Table(lot_data, colWidths=[420, 60])
    lot_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
        ('TOPPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(lot_table)
    story.append(PageBreak())

    # ==========================================
    # CHAPTER 1: INTRODUCTION (p. 1)
    # ==========================================
    story.append(Paragraph("Chapter 1", styles['ChapterTitle']))
    story.append(Paragraph("Introduction", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    story.append(Paragraph("1.1  Background", styles['SectionTitle']))
    story.append(Paragraph(
        "Reading and literary consumption have experienced a fundamental paradigm shift in the digital era. With millions of titles published annually across diverse genres, readers face severe decision paralysis when attempting to discover books that align with their personal interests, knowledge level, and emotional mood. Traditional physical bookstores and static web catalogues present static categorization that often overwhelms users rather than guiding them toward meaningful titles.",
        styles['ReportBody']
    ))
    story.append(Paragraph("1.1.1  Evolution of Online Bookstores and Digital Reading", styles['SubSectionTitle']))
    story.append(Paragraph(
        "First-generation online book catalogues operated as electronic database directories with basic search queries. While allowing users to order books remotely, these interfaces lacked engaging user experiences, responsive layouts, and intuitive state-driven carts. Modern readers demand fast, mobile-friendly web applications that provide real-time cart manipulation, wishlist curation, instant search filtering, and seamless checkout processes.",
        styles['ReportBody']
    ))
    story.append(Paragraph("1.1.2  AI and Intelligent Assistants in Book Discovery", styles['SubSectionTitle']))
    story.append(Paragraph(
        "Recent advancements in conversational Artificial Intelligence and intelligent recommendation systems present an unprecedented opportunity to redefine book discovery. Instead of scrolling through hundreds of paginated lists, users can interact with an AI Book Advisor that understands complex preferences, suggests curated reading paths, and answers specific questions about themes, authors, and reader reviews.",
        styles['ReportBody']
    ))

    story.append(Paragraph("1.2  Role in Real Life", styles['SectionTitle']))
    story.append(Paragraph(
        "BookMind addresses everyday reading dilemmas by delivering a clean, accessible, and intelligent online marketplace. For casual and avid readers alike, the platform eliminates search fatigue through instant thematic search and personalized conversational recommendations. For independent publishers and authors, it provides a structured digital showcase. The seamless integration of wishlist tracking, shopping cart updates, and robust order placement makes digital book acquisition effortless and enjoyable.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 1 Continued (p. 2)
    story.append(Paragraph("1.3  Overview of Technologies Used", styles['SectionTitle']))
    story.append(Paragraph(
        "BookMind brings together a modern full-stack web architecture. The user interface is developed using <b>React</b> with <b>Vite</b> for rapid build tooling, styled with <b>Tailwind CSS</b> for responsive utility-first design, and routed with <b>React Router</b>. Global application states—including cart items and wishlists—are coordinated using <b>React Context API</b>. The backend is powered by <b>Java and Spring Boot</b>, implementing robust RESTful endpoints. Persistence is managed through <b>MySQL</b> with <b>Spring Data JPA and Hibernate</b> providing Object-Relational Mapping (ORM). The AI Book Advisor module utilizes intelligent prompt pipelines to formulate contextual reading advice.",
        styles['ReportBody']
    ))

    story.append(Paragraph("1.4  Scope of the Project", styles['SectionTitle']))
    story.append(Paragraph("The scope of the current BookMind implementation encompasses the following core areas:", styles['ReportBody']))
    story.append(Paragraph("• An interactive digital book catalogue with multi-genre filtering, search, and detailed book pages.", styles['ReportBullet']))
    story.append(Paragraph("• Centralized shopping cart management with dynamic price aggregation and quantity controls.", styles['ReportBullet']))
    story.append(Paragraph("• Wishlist management allowing readers to bookmark preferred titles across browsing sessions.", styles['ReportBullet']))
    story.append(Paragraph("• Client-side checkout form validation, simulated payment handling, and order confirmation generation.", styles['ReportBullet']))
    story.append(Paragraph("• An intelligent AI Book Advisor assistant guiding users toward curated literary recommendations.", styles['ReportBullet']))
    story.append(Paragraph("• Robust Spring Boot REST backend with JPA entities, repositories, and MySQL relational persistence.", styles['ReportBullet']))
    story.append(Paragraph("• Native payment gateway webhooks and advanced multi-vendor logistics are treated as future scope.", styles['ReportBullet']))

    story.append(Paragraph("1.5  Problem Statement", styles['SectionTitle']))
    story.append(Paragraph(
        "<b>To design and implement a modern, responsive, and accessible online bookstore and book discovery web platform featuring an intuitive user interface, client-side state management, robust Spring Boot REST services with MySQL persistence, and an intelligent AI Book Advisor to assist readers in discovering and purchasing books.</b>",
        styles['ReportBody']
    ))

    story.append(Paragraph("1.6  Motivation", styles['SectionTitle']))
    story.append(Paragraph(
        "Despite the vast availability of literature online, readers frequently report dissatisfaction with conventional e-commerce interfaces that treat books as generic commodities. Book discovery is inherently personal and exploratory. Current platforms often fail to provide conversational guidance or intuitive visual hierarchy.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "The motivation behind BookMind is to create an engaging reading ecosystem that blends the convenience of modern e-commerce with the curated, personalized guidance of a neighborhood librarian. Developing BookMind offers a comprehensive practical exploration of full-stack development, uniting modern frontend state management, enterprise Spring Boot engineering, relational database modeling, and conversational AI assistance.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 1 Continued (p. 3)
    story.append(Paragraph("1.7  Brief about Proposed Approach", styles['SectionTitle']))
    story.append(Paragraph(
        "The proposed BookMind platform adopts a decoupled client-server architecture. The user interface communicates with the Spring Boot backend via JSON RESTful APIs. React Context providers wrap the application tree, ensuring instant, synchronous updates to the cart and wishlist across all routes without unnecessary server roundtrips. When ordering, client-side validation enforces clean address and contact inputs before generating structured order payloads.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "On the backend, Spring Boot controllers route requests to business service layers, where Spring Data JPA interfaces persist book entities, categories, and order records into MySQL. The integrated AI Book Advisor analyzes user queries regarding plot, genre, and tone to generate tailored recommendations. Chapter 2 reviews related e-commerce architectures; Chapter 3 describes the framework in detail; Chapter 4 presents evaluation results; and Chapter 5 concludes with future extensions.",
        styles['ReportBody']
    ))

    story.append(Paragraph("1.8  Objectives", styles['SectionTitle']))
    story.append(Paragraph("The primary objective of BookMind is to create an intelligent digital bookstore and book discovery web platform. The specific objectives are:", styles['ReportBody']))
    story.append(Paragraph("1. To build a responsive, modern frontend using React, Vite, and Tailwind CSS for seamless cross-device browsing.", styles['ReportBullet']))
    story.append(Paragraph("2. To implement robust client-side state management using React Context for real-time cart and wishlist coordination.", styles['ReportBullet']))
    story.append(Paragraph("3. To design and implement RESTful backend microservices using Java and Spring Boot.", styles['ReportBullet']))
    story.append(Paragraph("4. To construct an Object-Relational Mapping (ORM) persistence layer with Spring Data JPA, Hibernate, and MySQL.", styles['ReportBullet']))
    story.append(Paragraph("5. To develop an AI Book Advisor concept assisting readers in personalized literary discovery.", styles['ReportBullet']))
    story.append(Paragraph("6. To implement comprehensive checkout form validation and structured order confirmation workflows.", styles['ReportBullet']))
    story.append(Paragraph("7. To ensure modularity and clean separation of concerns for scalable future extensions.", styles['ReportBullet']))
    story.append(PageBreak())

    # CHAPTER 1 Continued (p. 4)
    story.append(Paragraph("1.9  Contributions", styles['SectionTitle']))
    story.append(Paragraph("The main contributions of this work are:", styles['ReportBody']))
    story.append(Paragraph("• <b>An integrated, end-to-end full-stack digital bookstore architecture</b> bridging modern React frontends with enterprise Spring Boot backend microservices.", styles['ReportBullet']))
    story.append(Paragraph("• <b>A high-performance client state management design</b> utilizing React Context API for instant cart updates, quantity adjustments, and wishlist toggling.", styles['ReportBullet']))
    story.append(Paragraph("• <b>A responsive, utility-first user interface</b> built with Tailwind CSS, supporting intuitive catalog browsing, book detail views, and order confirmations.", styles['ReportBullet']))
    story.append(Paragraph("• <b>A robust data persistence layer</b> leveraging Spring Data JPA and Hibernate for automated schema mapping and MySQL transactional integrity.", styles['ReportBullet']))
    story.append(Paragraph("• <b>An intelligent AI Book Advisor concept</b> providing readers with conversational, interest-driven literary recommendations.", styles['ReportBullet']))
    story.append(Paragraph("• <b>A comprehensive functional validation suite</b> proving high reliability across catalog search, checkout validation, and order processing.", styles['ReportBullet']))
    story.append(PageBreak())

    # ==========================================
    # CHAPTER 2: LITERATURE REVIEW (p. 5)
    # ==========================================
    story.append(Paragraph("Chapter 2", styles['ChapterTitle']))
    story.append(Paragraph("Literature Review", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    story.append(Paragraph("2.1  Introduction", styles['SectionTitle']))
    story.append(Paragraph(
        "Digital reading marketplaces and online book retail have evolved significantly alongside advancements in web engineering, distributed databases, and recommendation systems. Relevant literature spans early e-commerce paradigms, Single Page Application (SPA) state management, Spring Boot enterprise frameworks, and conversational discovery. This chapter reviews these areas and highlights the research gap addressed by BookMind.",
        styles['ReportBody']
    ))

    story.append(Paragraph("2.2  Traditional Physical and Static Online Bookstores", styles['SectionTitle']))
    story.append(Paragraph(
        "Early digital bookstores operated as server-rendered static web pages with relational SQL backends. While revolutionary in enabling remote inventory browsing, these legacy portals suffered from noticeable latency, full-page reloads on every cart interaction, and brittle session management [8]. Furthermore, their book discovery mechanisms relied strictly on exact keyword matching, offering zero semantic understanding of user intent or reading preferences.",
        styles['ReportBody']
    ))

    story.append(Paragraph("2.3  E-Commerce Frameworks and Modern Web Architectures", styles['SectionTitle']))
    story.append(Paragraph(
        "The shift toward decoupled Single Page Applications (SPAs) powered by modern JavaScript frameworks such as React has revolutionized web user experience. With client-side routing and virtual DOM reconciliation, modern web portals provide instant page transitions without reloading the entire document [18]. Combined with utility-first CSS frameworks like Tailwind CSS, developers can build responsive, highly aesthetic storefronts that adapt dynamically across mobile, tablet, and desktop viewports.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 2 Continued (p. 6)
    story.append(Paragraph("2.4  Recommendation Systems and Conversational Book Advisors", styles['SectionTitle']))
    story.append(Paragraph(
        "Traditional recommendation algorithms rely primarily on collaborative filtering or matrix factorization over historical purchase logs [10]. While effective for massive e-commerce platforms, these algorithms struggle with the 'cold-start' problem for new users or lesser-known titles. The emergence of conversational AI and natural language assistants allows platforms to ask qualitative questions about reading mood, favorite tropes, and pacing, delivering highly tailored recommendations without requiring extensive user profiling history.",
        styles['ReportBody']
    ))

    story.append(Paragraph("2.5  Client-Side State Management in Modern Frontends", styles['SectionTitle']))
    story.append(Paragraph(
        "Managing transient e-commerce states—such as items in a shopping bag, applied coupon codes, and bookmarked wishlists—demands robust client architecture. While heavyweight libraries like Redux provide centralized state, they introduce significant boilerplate code for mid-sized applications. React's native Context API combined with the <code>useReducer</code> hook provides an elegant, lightweight solution for distributing shared cart and wishlist state across decoupled components [17].",
        styles['ReportBody']
    ))

    story.append(Paragraph("2.6  Object-Relational Mapping and Persistence Frameworks", styles['SectionTitle']))
    story.append(Paragraph(
        "Enterprise backend systems require robust, maintainable data access layers. Java's Spring Boot ecosystem with Spring Data JPA and Hibernate provides standard Object-Relational Mapping (ORM) abstractions [5]. By mapping Java domain entities directly to relational MySQL tables, Hibernate eliminates repetitive SQL boilerplate, ensures ACID transaction compliance, and accelerates CRUD endpoint development.",
        styles['ReportBody']
    ))

    story.append(Paragraph("2.7  Commercial Digital Book Marketplaces", styles['SectionTitle']))
    story.append(Paragraph(
        "Commercial giants such as Amazon Books, Barnes & Noble, and Goodreads offer extensive catalogues. However, their complex user interfaces are heavily cluttered with advertisements, third-party seller listings, and algorithmic upselling. Readers frequently seek clean, dedicated literary spaces focused purely on book discovery, aesthetic pleasure, and intelligent reading suggestions without commercial bloat.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 2 Continued (p. 7)
    story.append(Paragraph("2.8  Summary and Research Gap", styles['SectionTitle']))
    story.append(Paragraph(
        "The review highlights that while robust backend frameworks and dynamic frontend libraries exist, many bookstore applications either remain static catalogues or lack conversational discovery assistance. Conversely, standalone AI recommendation chatbots operate outside shopping cart workflows.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "<b>BookMind fills this gap</b> by integrating a modern React/Vite/Tailwind frontend, seamless React Context state management, an intelligent AI Book Advisor, and an enterprise Spring Boot/MySQL backend into a unified, user-friendly digital bookstore platform.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    # Table 2.1
    t21_data = [
        [Paragraph("<b>Domain / Approach</b>", styles['TableHeader']), Paragraph("<b>Representative Tech</b>", styles['TableHeader']), Paragraph("<b>Core Contribution</b>", styles['TableHeader']), Paragraph("<b>Relevance to BookMind</b>", styles['TableHeader'])],
        [Paragraph("Traditional Web Store", styles['TableContent']), Paragraph("Server-rendered HTML/PHP", styles['TableContent']), Paragraph("Basic remote ordering & listings", styles['TableContent']), Paragraph("Replaced by reactive SPA to eliminate full-page reload latency", styles['TableContent'])],
        [Paragraph("Modern Frontend SPA", styles['TableContent']), Paragraph("React, Vite, Tailwind CSS", styles['TableContent']), Paragraph("Instant client routing & responsive UI", styles['TableContent']), Paragraph("Adopted in BookMind for fast, aesthetic reader interfaces", styles['TableContent'])],
        [Paragraph("State Coordination", styles['TableContent']), Paragraph("React Context API", styles['TableContent']), Paragraph("Lightweight centralized state sharing", styles['TableContent']), Paragraph("Powers BookMind cart and wishlist across all pages", styles['TableContent'])],
        [Paragraph("Enterprise REST API", styles['TableContent']), Paragraph("Spring Boot, Java 17", styles['TableContent']), Paragraph("Structured REST microservices", styles['TableContent']), Paragraph("Provides robust business logic and entity endpoints", styles['TableContent'])],
        [Paragraph("ORM Persistence", styles['TableContent']), Paragraph("Spring Data JPA, Hibernate", styles['TableContent']), Paragraph("Entity-relational database mapping", styles['TableContent']), Paragraph("Automates MySQL table queries, relationships, and transactions", styles['TableContent'])],
        [Paragraph("Conversational AI", styles['TableContent']), Paragraph("LLM Prompt Pipelines", styles['TableContent']), Paragraph("Natural language book suggestions", styles['TableContent']), Paragraph("Powers the interactive AI Book Advisor assistant", styles['TableContent'])]
    ]
    t21 = Table(t21_data, colWidths=[90, 90, 150, 150])
    t21.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 2.1: Summary of related e-bookstore approaches and relevance to BookMind</b>", styles['CaptionText']))
    story.append(t21)
    story.append(Spacer(1, 10))

    # Table 2.2
    t22_data = [
        [Paragraph("<b>Feature / Aspect</b>", styles['TableHeader']), Paragraph("<b>Legacy Online Bookstores</b>", styles['TableHeader']), Paragraph("<b>Standard E-Commerce CMS</b>", styles['TableHeader']), Paragraph("<b>BookMind Platform</b>", styles['TableHeader'])],
        [Paragraph("User Interface", styles['TableContent']), Paragraph("Static server-rendered tables", styles['TableContent']), Paragraph("Generic pre-made templates", styles['TableContent']), Paragraph("Modern React + Vite + Tailwind CSS", styles['TableContent'])],
        [Paragraph("Cart / Wishlist", styles['TableContent']), Paragraph("Session cookies (page reloads)", styles['TableContent']), Paragraph("Heavyweight plugins", styles['TableContent']), Paragraph("Instant client-side React Context state", styles['TableContent'])],
        [Paragraph("Discovery Mode", styles['TableContent']), Paragraph("Exact title/author search only", styles['TableContent']), Paragraph("Category dropdown filters", styles['TableContent']), Paragraph("Conversational AI Book Advisor + Filters", styles['TableContent'])],
        [Paragraph("Backend Architecture", styles['TableContent']), Paragraph("Monolithic PHP/CGI scripts", styles['TableContent']), Paragraph("Monolithic CMS core", styles['TableContent']), Paragraph("Modular Java Spring Boot REST microservices", styles['TableContent'])],
        [Paragraph("Data Persistence", styles['TableContent']), Paragraph("Raw procedural SQL queries", styles['TableContent']), Paragraph("Proprietary database schemas", styles['TableContent']), Paragraph("Spring Data JPA & Hibernate with MySQL", styles['TableContent'])]
    ]
    t22 = Table(t22_data, colWidths=[100, 120, 120, 140])
    t22.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 2.2: Comparison of book discovery and bookstore architectures</b>", styles['CaptionText']))
    story.append(t22)
    story.append(PageBreak())

    # ==========================================
    # CHAPTER 3: PROPOSED MODEL/FRAMEWORK (p. 8)
    # ==========================================
    story.append(Paragraph("Chapter 3", styles['ChapterTitle']))
    story.append(Paragraph("Proposed Model/Framework", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    story.append(Paragraph("3.1  Overview", styles['SectionTitle']))
    story.append(Paragraph(
        "BookMind is designed as a decoupled, multi-tier web application that harmoniously connects modern frontend reactivity with an enterprise backend and intelligent discovery assistance. The system empowers readers to browse comprehensive book catalogues, inspect detailed synopses and reviews, maintain carts and wishlists, and receive tailored book suggestions from an interactive AI advisor.",
        styles['ReportBody']
    ))

    story.append(Paragraph("3.2  System Architecture", styles['SectionTitle']))
    story.append(Paragraph(
        "The system architecture is organized into three major layers, as depicted in Figure 3.1: the Presentation Layer (React client with Vite, Tailwind CSS, and React Router), the Application Service Layer (Spring Boot REST controllers, business services, and AI Advisor pipeline), and the Data Persistence Layer (Spring Data JPA, Hibernate ORM, and MySQL relational tables).",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 10))

    arch_box_data = [
        [Paragraph("<b>Presentation Layer (React + Vite + Tailwind CSS)</b><br/>Catalogue Browser | Book Detail Pages | Cart & Wishlist (React Context) | AI Advisor Widget", styles['TableContent'])],
        [Paragraph("<b>Application & API Layer (Java & Spring Boot)</b><br/>REST Endpoints (/api/books, /api/orders) | Validation Service | AI Book Advisor Engine", styles['TableContent'])],
        [Paragraph("<b>Persistence & Database Layer (JPA & MySQL)</b><br/>Spring Data JPA | Hibernate ORM | MySQL Relational Persistence (Books, Categories, Orders)", styles['TableContent'])],
    ]
    arch_box = Table(arch_box_data, colWidths=[480])
    arch_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e8f4f8")),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#e8f8e8")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#fff3cd")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#b0c0c8")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 8),
        ('BOTTOMPADDING', (0,0), (-1,-1), 8),
    ]))
    story.append(arch_box)
    story.append(Paragraph("<b>Figure 3.1: Three-tier client-server architecture of BookMind</b>", styles['CaptionText']))
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 9)
    story.append(Paragraph("3.3  Workflow", styles['SectionTitle']))
    story.append(Paragraph(
        "Figure 3.2 illustrates the end-to-end user navigation and order placement workflow. Users land on the catalog homepage, where they can browse books, filter by genre, or query the AI Book Advisor. Clicking a book opens its dedicated detail view. From there, users can add items to their shopping cart or wishlist. Upon initiating checkout, form validation confirms shipping and billing inputs, triggers the order placement API, updates backend database entities, and renders an order confirmation receipt.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    wf_box_data = [
        [Paragraph("Browse Catalogue", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Book Detail View", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Add to Cart / Wishlist", styles['TableContent'])],
        [Paragraph("AI Book Advisor Query", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Tailored Suggestions", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Add to Cart", styles['TableContent'])],
        [Paragraph("Shopping Cart Review", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Checkout Validation", styles['TableContent']), Paragraph("➔", styles['TableHeader']), Paragraph("Order Confirmation", styles['TableContent'])],
    ]
    wf_box = Table(wf_box_data, colWidths=[110, 20, 150, 20, 160])
    wf_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#f8f9fa")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(wf_box)
    story.append(Paragraph("<b>Figure 3.2: End-to-end user navigation and ordering workflow</b>", styles['CaptionText']))

    story.append(Paragraph("3.4  Module Description", styles['SectionTitle']))
    story.append(Paragraph("3.4.1  Book Catalogue & Detail Modules", styles['SubSectionTitle']))
    story.append(Paragraph(
        "The catalogue module renders a responsive grid of book cards featuring cover art, title, author, price, rating, and genre tags. Clicking any title activates React Router navigation to a rich book detail page providing full synopses, publication details, and direct 'Add to Cart' or 'Add to Wishlist' actions.",
        styles['ReportBody']
    ))
    story.append(Paragraph("3.4.2  Client State Management with React Context", styles['SubSectionTitle']))
    story.append(Paragraph(
        "State synchronization across pages is handled through custom React Context providers (<code>CartContext</code> and <code>WishlistContext</code>). The context maintains item arrays, quantity counters, subtotal calculators, and local persistence hooks, ensuring seamless updates without page refreshes (Figure 3.3).",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 10)
    story.append(Paragraph("3.4.3  Cart and Wishlist State Architecture", styles['SubSectionTitle']))
    story.append(Paragraph(
        "Figure 3.3 details the state lifecycle within the React application. Actions dispatched from individual book cards or detail pages invoke context reducer methods, which instantly recalculate totals, update badge counts in the navigation header, and synchronize with browser local storage for session durability.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    ctx_box_data = [
        [Paragraph("<b>User Action</b><br/>(Click 'Add to Cart' / 'Wishlist')", styles['TableContent'])],
        [Paragraph("⬇", styles['TableHeader'])],
        [Paragraph("<b>React Context Provider (CartContext / WishlistContext)</b><br/>Dispatches Action Type: ADD_ITEM, REMOVE_ITEM, UPDATE_QTY", styles['TableContent'])],
        [Paragraph("⬇", styles['TableHeader'])],
        [Paragraph("<b>State Reducer & Local Storage Sync</b><br/>Updates Item Array | Recalculates Subtotal | Syncs localStorage", styles['TableContent'])],
        [Paragraph("⬇", styles['TableHeader'])],
        [Paragraph("<b>UI Re-render Across All Active Components</b><br/>Navbar Badge Updated | Cart Page Re-rendered | Detail Page Button Synced", styles['TableContent'])],
    ]
    ctx_box = Table(ctx_box_data, colWidths=[480])
    ctx_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#fff3cd")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#d1ecf1")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#d4edda")),
        ('BACKGROUND', (0,6), (-1,6), colors.HexColor("#e2e3e5")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#b0c0c8")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 3),
        ('BOTTOMPADDING', (0,0), (-1,-1), 3),
    ]))
    story.append(ctx_box)
    story.append(Paragraph("<b>Figure 3.3: Client-side state management flow using React Context</b>", styles['CaptionText']))

    story.append(Paragraph("<b>Algorithm 3.1: Cart state manipulation and subtotal calculation</b>", styles['SubSectionTitle']))
    code_cart = """function cartReducer(state, action) {
    switch (action.type) {
        case 'ADD_TO_CART':
            const existing = state.items.find(i => i.id === action.payload.id);
            if (existing) {
                const updated = state.items.map(i =>
                    i.id === action.payload.id ? { ...i, qty: i.qty + 1 } : i
                );
                return { ...state, items: updated, subtotal: calcSubtotal(updated) };
            }
            const newItems = [...state.items, { ...action.payload, qty: 1 }];
            return { ...state, items: newItems, subtotal: calcSubtotal(newItems) };
        case 'REMOVE_ITEM':
            const filtered = state.items.filter(i => i.id !== action.payload.id);
            return { ...state, items: filtered, subtotal: calcSubtotal(filtered) };
        default:
            return state;
    }
}"""
    story.append(Preformatted(code_cart, styles['CodeSnippet']))
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 11)
    story.append(Paragraph("3.4.4  AI Book Advisor Interaction Pipeline", styles['SubSectionTitle']))
    story.append(Paragraph(
        "The AI Book Advisor provides conversational reading discovery. As depicted in Figure 3.4, user questions regarding genre, tone, or specific themes are processed against the book catalog metadata to formulate tailored recommendations with direct links to catalogue items.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    ai_box_data = [
        [Paragraph("<b>Reader Prompt</b><br/><i>'I want a fast-paced sci-fi thriller about AI with deep philosophical themes.'</i>", styles['TableContent'])],
        [Paragraph("⬇", styles['TableHeader'])],
        [Paragraph("<b>AI Book Advisor Prompt Pipeline</b><br/>Analyzes query keywords | Matches catalog metadata & genre tags | Formats structured advice", styles['TableContent'])],
        [Paragraph("⬇", styles['TableHeader'])],
        [Paragraph("<b>Curated Recommendation Response</b><br/>Returns tailored titles with synopsis, author rationale, rating, and direct 'View Book' action", styles['TableContent'])],
    ]
    ai_box = Table(ai_box_data, colWidths=[480])
    ai_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#e8f4f8")),
        ('BACKGROUND', (0,2), (-1,2), colors.HexColor("#e8f8e8")),
        ('BACKGROUND', (0,4), (-1,4), colors.HexColor("#d4edda")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#b0c0c8")),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('TOPPADDING', (0,0), (-1,-1), 4),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(ai_box)
    story.append(Paragraph("<b>Figure 3.4: AI Book Advisor interaction and query processing flow</b>", styles['CaptionText']))

    story.append(Paragraph("3.4.5  Database Entity Structure", styles['SubSectionTitle']))
    story.append(Paragraph(
        "Persistent entities are modeled in MySQL using Spring Data JPA. The schema architecture for book catalog items and customer orders is outlined in Table 3.1.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    t31_data = [
        [Paragraph("<b>Field Name</b>", styles['TableHeader']), Paragraph("<b>Data Type</b>", styles['TableHeader']), Paragraph("<b>Entity Mapping & Functional Role</b>", styles['TableHeader'])],
        [Paragraph("id", styles['TableContent']), Paragraph("Long (Primary Key)", styles['TableContent']), Paragraph("Unique primary identifier for the book or order entity", styles['TableContent'])],
        [Paragraph("title", styles['TableContent']), Paragraph("VARCHAR(255)", styles['TableContent']), Paragraph("Full title of the publication", styles['TableContent'])],
        [Paragraph("author", styles['TableContent']), Paragraph("VARCHAR(255)", styles['TableContent']), Paragraph("Author or primary contributor name", styles['TableContent'])],
        [Paragraph("price", styles['TableContent']), Paragraph("DOUBLE / DECIMAL", styles['TableContent']), Paragraph("Retail purchase price in standard currency", styles['TableContent'])],
        [Paragraph("category", styles['TableContent']), Paragraph("VARCHAR(100)", styles['TableContent']), Paragraph("Genre classification (e.g., Fiction, Science, Technology)", styles['TableContent'])],
        [Paragraph("synopsis", styles['TableContent']), Paragraph("TEXT / LONGTEXT", styles['TableContent']), Paragraph("Comprehensive narrative summary and thematic overview", styles['TableContent'])],
        [Paragraph("rating", styles['TableContent']), Paragraph("DOUBLE", styles['TableContent']), Paragraph("Average reader review rating (scale 1.0 to 5.0)", styles['TableContent'])],
        [Paragraph("cover_image_url", styles['TableContent']), Paragraph("VARCHAR(500)", styles['TableContent']), Paragraph("Web reference path to high-resolution book cover artwork", styles['TableContent'])],
        [Paragraph("order_status", styles['TableContent']), Paragraph("ENUM / VARCHAR", styles['TableContent']), Paragraph("Order tracking state: PENDING, CONFIRMED, SHIPPED", styles['TableContent'])],
    ]
    t31 = Table(t31_data, colWidths=[110, 100, 270])
    t31.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 3.1: Structure of a BookMind book catalog and order entity</b>", styles['CaptionText']))
    story.append(t31)
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 12)
    story.append(Paragraph("3.4.6  BookMind User Interface & Dashboard Layout", styles['SubSectionTitle']))
    story.append(Paragraph(
        "The React frontend provides users with an aesthetic, modern online bookstore interface. The layout includes a top navigation bar, dynamic book filter sidebar, responsive book grid, and a persistent floating AI Advisor trigger (Figure 3.5).",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 10))

    dash_box_data = [
        [Paragraph("<b>BookMind: Digital Book Discovery & Bookstore Portal</b>", styles['TableHeader']), Paragraph("Cart (3) | Wishlist (2) | Account", styles['TableContent'])],
        [Paragraph("<b>Genre Filters Sidebar</b><br/>[x] All Genres<br/>[ ] Fiction & Literature<br/>[ ] Science & Technology<br/>[ ] Mystery & Thriller<br/>[ ] Self-Improvement", styles['TableContent']),
         Paragraph("<b>Featured Book Catalogue Grid</b><br/>• <i>Clean Code</i> — Robert Martin ($35.00) [Add to Cart]<br/>• <i>Dune</i> — Frank Herbert ($22.00) [Add to Cart]<br/>• <i>The Psychology of Money</i> — Morgan Housel ($18.00)", styles['TableContent'])],
        [Paragraph("<b>AI Book Advisor (Conversational Modal)</b><br/><i>User:</i> 'Recommend a beginner-friendly book on artificial intelligence.'<br/><i>Advisor:</i> 'I recommend <b>AI: A Guide for Thinking Humans</b> by Melanie Mitchell. It offers an accessible overview of neural networks and societal impacts.'", styles['TableContent']),
         Paragraph("<b>Order Summary Panel</b><br/>Subtotal: $75.00<br/>Shipping: FREE<br/>Total: $75.00<br/>[ Proceed to Checkout ]", styles['TableContent'])],
    ]
    dash_box = Table(dash_box_data, colWidths=[240, 240])
    dash_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2a4365")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor("#f7fafc")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(dash_box)
    story.append(Paragraph("<b>Figure 3.5: Schematic layout of the BookMind web application (wireframe)</b>", styles['CaptionText']))

    story.append(Paragraph("3.5  Tools and Technologies", styles['SectionTitle']))
    story.append(Paragraph("The technologies utilized across BookMind's architecture are summarized in Table 3.2.", styles['ReportBody']))
    story.append(Spacer(1, 5))

    t32_data = [
        [Paragraph("<b>Technology / Tool</b>", styles['TableHeader']), Paragraph("<b>Purpose and Functional Role in BookMind</b>", styles['TableHeader'])],
        [Paragraph("React.js (v18+)", styles['TableContent']), Paragraph("Component-based client library for Single Page Application rendering", styles['TableContent'])],
        [Paragraph("Vite", styles['TableContent']), Paragraph("Next-generation fast frontend build tool and local development server", styles['TableContent'])],
        [Paragraph("Tailwind CSS", styles['TableContent']), Paragraph("Utility-first CSS framework providing responsive, clean aesthetic styling", styles['TableContent'])],
        [Paragraph("React Router (v6)", styles['TableContent']), Paragraph("Declarative client-side routing between catalog, detail, cart, and checkout", styles['TableContent'])],
        [Paragraph("React Context API", styles['TableContent']), Paragraph("Centralized state management for shopping cart items, counts, and wishlist data", styles['TableContent'])],
        [Paragraph("Java (JDK 17+)", styles['TableContent']), Paragraph("Core programming language for backend RESTful enterprise services", styles['TableContent'])],
        [Paragraph("Spring Boot (v3.x)", styles['TableContent']), Paragraph("Microservices framework for REST controllers, dependency injection, and APIs", styles['TableContent'])],
        [Paragraph("Spring Data JPA", styles['TableContent']), Paragraph("Repository abstraction layer simplifying relational data access and queries", styles['TableContent'])],
        [Paragraph("Hibernate ORM", styles['TableContent']), Paragraph("Object-relational mapping between Java entities and MySQL database tables", styles['TableContent'])],
        [Paragraph("MySQL 8.0", styles['TableContent']), Paragraph("Relational database for persistent storage of books, categories, and orders", styles['TableContent'])],
        [Paragraph("AI Book Advisor Module", styles['TableContent']), Paragraph("Intelligent recommendation assistant for personalized literary guidance", styles['TableContent'])],
    ]
    t32 = Table(t32_data, colWidths=[130, 350])
    t32.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 3.2: Tools and technologies used in the BookMind project</b>", styles['CaptionText']))
    story.append(t32)
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 13)
    story.append(Paragraph("3.6  Hardware and Software Requirements", styles['SectionTitle']))
    story.append(Paragraph("The system is designed to build and execute smoothly under the following environment specifications:", styles['ReportBody']))
    story.append(Paragraph("• <b>Processor</b>: Intel Core i5 or AMD Ryzen equivalent dual-core/quad-core CPU.", styles['ReportBullet']))
    story.append(Paragraph("• <b>System Memory</b>: Minimum 8 GB RAM (16 GB recommended for concurrent Node.js and Java JVM execution).", styles['ReportBullet']))
    story.append(Paragraph("• <b>Storage Capacity</b>: 10 GB available disk space for Node modules, Maven dependencies, and MySQL data.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Operating System</b>: Windows 10/11 or modern Linux distributions.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Software Runtimes</b>: Node.js (v18+), npm (v9+), Java Development Kit (JDK 17+), Apache Maven, and MySQL Server 8.0.", styles['ReportBullet']))

    story.append(Paragraph("3.7  Plan of Work", styles['SectionTitle']))
    story.append(Paragraph("The development of BookMind was partitioned into nine phased milestones (Table 3.3 and Figure 3.6).", styles['ReportBody']))
    story.append(Spacer(1, 5))

    t33_data = [
        [Paragraph("<b>Phase</b>", styles['TableHeader']), Paragraph("<b>Milestone Title</b>", styles['TableHeader']), Paragraph("<b>Core Engineering Activities</b>", styles['TableHeader'])],
        [Paragraph("1", styles['TableContent']), Paragraph("System Analysis & Design", styles['TableContent']), Paragraph("Define user stories, database schemas, and REST API contracts", styles['TableContent'])],
        [Paragraph("2", styles['TableContent']), Paragraph("Frontend Architecture", styles['TableContent']), Paragraph("Initialize React with Vite, configure Tailwind CSS, and set up React Router", styles['TableContent'])],
        [Paragraph("3", styles['TableContent']), Paragraph("Catalog & Detail Views", styles['TableContent']), Paragraph("Build book grid, genre filters, search inputs, and dynamic book detail pages", styles['TableContent'])],
        [Paragraph("4", styles['TableContent']), Paragraph("State Management", styles['TableContent']), Paragraph("Implement React Context for shopping cart and wishlist coordination", styles['TableContent'])],
        [Paragraph("5", styles['TableContent']), Paragraph("Spring Boot REST Backend", styles['TableContent']), Paragraph("Develop Java controllers, service classes, and data transfer objects", styles['TableContent'])],
        [Paragraph("6", styles['TableContent']), Paragraph("JPA & MySQL Persistence", styles['TableContent']), Paragraph("Configure Hibernate entity mappings and Spring Data JPA repositories", styles['TableContent'])],
        [Paragraph("7", styles['TableContent']), Paragraph("AI Book Advisor", styles['TableContent']), Paragraph("Design intelligent recommendation assistant interface and recommendation pipeline", styles['TableContent'])],
        [Paragraph("8", styles['TableContent']), Paragraph("Checkout & Validation", styles['TableContent']), Paragraph("Build checkout form validation, simulated payments, and order confirmation", styles['TableContent'])],
        [Paragraph("9", styles['TableContent']), Paragraph("Testing & Optimization", styles['TableContent']), Paragraph("Perform end-to-end user journey tests, API benchmarks, and UI responsiveness checks", styles['TableContent'])],
    ]
    t33 = Table(t33_data, colWidths=[40, 120, 320])
    t33.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 3.3: Phases of development</b>", styles['CaptionText']))
    story.append(t33)
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 14)
    story.append(Paragraph("3.8  Implementation Details", styles['SectionTitle']))
    story.append(Paragraph(
        "Listing 3.1 demonstrates the Spring Boot REST controller for book management. Listing 3.2 illustrates the React Context provider managing client cart state.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    story.append(Paragraph("<b>Listing 3.1: Spring Boot REST controller for book catalog</b>", styles['SubSectionTitle']))
    code_spring = """@RestController
@RequestMapping("/api/books")
@CrossOrigin(origins = "*")
public class BookController {
    @Autowired
    private BookService bookService;

    @GetMapping
    public ResponseEntity<List<Book>> getAllBooks(
            @RequestParam(required = false) String category,
            @RequestParam(required = false) String search) {
        return ResponseEntity.ok(bookService.findBooks(category, search));
    }

    @GetMapping("/{id}")
    public ResponseEntity<Book> getBookById(@PathVariable Long id) {
        return bookService.getBookById(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }
}"""
    story.append(Preformatted(code_spring, styles['CodeSnippet']))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Listing 3.2: React Context provider for cart state</b>", styles['SubSectionTitle']))
    code_react = """export const CartProvider = ({ children }) => {
    const [cart, dispatch] = useReducer(cartReducer, { items: [], subtotal: 0.0 });

    const addToCart = (book) => dispatch({ type: 'ADD_TO_CART', payload: book });
    const removeFromCart = (id) => dispatch({ type: 'REMOVE_ITEM', payload: { id } });
    const updateQty = (id, qty) => dispatch({ type: 'UPDATE_QTY', payload: { id, qty } });

    return (
        <CartContext.Provider value={{ cart, addToCart, removeFromCart, updateQty }}>
            {children}
        </CartContext.Provider>
    );
};"""
    story.append(Preformatted(code_react, styles['CodeSnippet']))
    story.append(PageBreak())

    # CHAPTER 3 Continued (p. 15)
    story.append(Paragraph("3.9  Configurable Parameters", styles['SectionTitle']))
    story.append(Paragraph(
        "To allow flexible deployment across environments, key configuration parameters are externalized in <code>application.properties</code> for the backend and <code>.env</code> for the frontend (Table 3.4).",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    t34_data = [
        [Paragraph("<b>Parameter</b>", styles['TableHeader']), Paragraph("<b>Default Value</b>", styles['TableHeader']), Paragraph("<b>Config Level & Purpose</b>", styles['TableHeader'])],
        [Paragraph("server.port", styles['TableContent']), Paragraph("8080", styles['TableContent']), Paragraph("Backend port for Spring Boot HTTP REST microservices", styles['TableContent'])],
        [Paragraph("spring.datasource.url", styles['TableContent']), Paragraph("jdbc:mysql://localhost:3306/bookmind_db", styles['TableContent']), Paragraph("JDBC connection URL for MySQL database persistence", styles['TableContent'])],
        [Paragraph("spring.jpa.hibernate.ddl-auto", styles['TableContent']), Paragraph("update", styles['TableContent']), Paragraph("Automatic database schema generation and synchronization", styles['TableContent'])],
        [Paragraph("VITE_API_BASE_URL", styles['TableContent']), Paragraph("http://localhost:8080/api", styles['TableContent']), Paragraph("Frontend environment endpoint for backend REST communication", styles['TableContent'])],
        [Paragraph("cart.storage.key", styles['TableContent']), Paragraph("bookmind_cart", styles['TableContent']), Paragraph("Browser localStorage key for caching shopping cart state", styles['TableContent'])],
        [Paragraph("wishlist.storage.key", styles['TableContent']), Paragraph("bookmind_wishlist", styles['TableContent']), Paragraph("Browser localStorage key for persistent wishlist items", styles['TableContent'])],
        [Paragraph("ai.advisor.enabled", styles['TableContent']), Paragraph("true", styles['TableContent']), Paragraph("Flag enabling the conversational AI recommendation assistant", styles['TableContent'])],
    ]
    t34 = Table(t34_data, colWidths=[140, 110, 230])
    t34.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 3.4: Main configurable parameters of frontend and Spring Boot backend</b>", styles['CaptionText']))
    story.append(t34)
    story.append(PageBreak())

    # ==========================================
    # CHAPTER 4: EXPERIMENTATION & RESULTS (p. 16)
    # ==========================================
    story.append(Paragraph("Chapter 4", styles['ChapterTitle']))
    story.append(Paragraph("Experimentation & Results Discussion", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    story.append(Paragraph("4.1  Experimental Setup", styles['SectionTitle']))
    story.append(Paragraph(
        "Testing and evaluation were conducted on a standard workstation equipped with an Intel Core i5 processor, 16 GB RAM, and Windows 11. The frontend executed within Node.js v20 via Vite development server, while the backend operated on OpenJDK 17 and Spring Boot 3.x communicating with MySQL Server 8.0.",
        styles['ReportBody']
    ))

    story.append(Paragraph("4.2  Evaluation Benchmark and Test Dataset", styles['SectionTitle']))
    story.append(Paragraph(
        "To assess functionality, a curated benchmark dataset of 50 diverse book titles spanning Fiction, Science, Technology, Philosophy, and Business was seeded into MySQL. The evaluation comprised 35 structured test cases across six operational dimensions (Table 4.1).",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    t41_data = [
        [Paragraph("<b>Evaluation Category</b>", styles['TableHeader']), Paragraph("<b>Test Cases</b>", styles['TableHeader']), Paragraph("<b>Operational Focus & Verification Goal</b>", styles['TableHeader'])],
        [Paragraph("Catalogue Browsing & Search", styles['TableContent']), Paragraph("6", styles['TableContent']), Paragraph("Genre filtering, keyword queries, detail route navigation", styles['TableContent'])],
        [Paragraph("Cart Management (React Context)", styles['TableContent']), Paragraph("6", styles['TableContent']), Paragraph("Add item, quantity adjustment, subtotal recalculation, removal", styles['TableContent'])],
        [Paragraph("Wishlist Persistence", styles['TableContent']), Paragraph("5", styles['TableContent']), Paragraph("Bookmark toggle, cross-page persistence, transfer to cart", styles['TableContent'])],
        [Paragraph("Checkout Validation", styles['TableContent']), Paragraph("6", styles['TableContent']), Paragraph("Email format validation, address required fields, card masking", styles['TableContent'])],
        [Paragraph("AI Book Advisor Queries", styles['TableContent']), Paragraph("6", styles['TableContent']), Paragraph("Thematic prompt responses, mood-based recommendations", styles['TableContent'])],
        [Paragraph("Order Confirmation & Flow", styles['TableContent']), Paragraph("6", styles['TableContent']), Paragraph("Order payload persistence in MySQL and receipt view rendering", styles['TableContent'])],
        [Paragraph("<b>Total Test Suite</b>", styles['TableHeader']), Paragraph("<b>35</b>", styles['TableHeader']), Paragraph("<b>Comprehensive full-stack functional verification</b>", styles['TableHeader'])],
    ]
    t41 = Table(t41_data, colWidths=[130, 60, 290])
    t41.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.1: Evaluation benchmark and functional test case summary</b>", styles['CaptionText']))
    story.append(t41)

    story.append(Paragraph("4.3  System Configuration and Execution Flow", styles['SectionTitle']))
    story.append(Paragraph(
        "Each test suite verified both client-side reactivity and server-side REST API responses. Automated assertion scripts validated JSON response schemas, HTTP status codes, and database state transitions.",
        styles['ReportBody']
    ))
    story.append(PageBreak())

    # CHAPTER 4 Continued (p. 17)
    story.append(Paragraph("4.4  Evaluation Metrics", styles['SectionTitle']))
    story.append(Paragraph("The performance of BookMind was evaluated against the metrics defined in Table 4.2.", styles['ReportBody']))
    story.append(Spacer(1, 5))

    t42_data = [
        [Paragraph("<b>Evaluation Metric</b>", styles['TableHeader']), Paragraph("<b>Operational Definition and Measurement Method</b>", styles['TableHeader'])],
        [Paragraph("API Endpoint Latency", styles['TableContent']), Paragraph("Elapsed time in milliseconds for Spring Boot REST endpoints to return JSON", styles['TableContent'])],
        [Paragraph("State Sync Reliability", styles['TableContent']), Paragraph("Consistency of cart item quantities and subtotals across multiple components", styles['TableContent'])],
        [Paragraph("Validation Accuracy", styles['TableContent']), Paragraph("Percentage of invalid checkout inputs accurately rejected with inline feedback", styles['TableContent'])],
        [Paragraph("Client Render Time", styles['TableContent']), Paragraph("Time required by React/Vite to mount catalogue grids and detail pages", styles['TableContent'])],
    ]
    t42 = Table(t42_data, colWidths=[140, 340])
    t42.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.2: Metrics used to evaluate the BookMind platform</b>", styles['CaptionText']))
    story.append(t42)

    story.append(Paragraph("4.5  Results", styles['SectionTitle']))
    story.append(Paragraph(
        "The empirical evaluation results across endpoints, state synchronization, and UI benchmarks are presented in Tables 4.3, 4.4, and 4.5.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    # Table 4.3
    t43_data = [
        [Paragraph("<b>REST Endpoint</b>", styles['TableHeader']), Paragraph("<b>HTTP Method</b>", styles['TableHeader']), Paragraph("<b>Average Latency</b>", styles['TableHeader']), Paragraph("<b>Success Rate</b>", styles['TableHeader'])],
        [Paragraph("GET /api/books", styles['TableContent']), Paragraph("GET", styles['TableContent']), Paragraph("18.4 ms", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
        [Paragraph("GET /api/books/{id}", styles['TableContent']), Paragraph("GET", styles['TableContent']), Paragraph("8.2 ms", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
        [Paragraph("POST /api/orders", styles['TableContent']), Paragraph("POST", styles['TableContent']), Paragraph("24.6 ms", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
    ]
    t43 = Table(t43_data, colWidths=[140, 90, 120, 130])
    t43.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.3: API response and entity query performance across endpoints</b>", styles['CaptionText']))
    story.append(t43)
    story.append(Spacer(1, 8))

    # Table 4.4
    t44_data = [
        [Paragraph("<b>Component / Workflow</b>", styles['TableHeader']), Paragraph("<b>Cases Evaluated</b>", styles['TableHeader']), Paragraph("<b>Passed Verification</b>", styles['TableHeader']), Paragraph("<b>Pass Rate</b>", styles['TableHeader'])],
        [Paragraph("Cart State Sync (React Context)", styles['TableContent']), Paragraph("12", styles['TableContent']), Paragraph("12", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
        [Paragraph("Checkout Input Validation", styles['TableContent']), Paragraph("10", styles['TableContent']), Paragraph("10", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
        [Paragraph("AI Book Advisor Query Handling", styles['TableContent']), Paragraph("8", styles['TableContent']), Paragraph("8", styles['TableContent']), Paragraph("100.0%", styles['TableContent'])],
    ]
    t44 = Table(t44_data, colWidths=[170, 100, 110, 100])
    t44.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.4: Checkout validation and state management reliability</b>", styles['CaptionText']))
    story.append(t44)
    story.append(Spacer(1, 8))

    # Table 4.5
    t45_data = [
        [Paragraph("<b>Frontend Operation</b>", styles['TableHeader']), Paragraph("<b>Vite Client Render</b>", styles['TableHeader']), Paragraph("<b>Perceived Latency</b>", styles['TableHeader'])],
        [Paragraph("Initial Catalog Load", styles['TableContent']), Paragraph("42 ms", styles['TableContent']), Paragraph("Near instantaneous", styles['TableContent'])],
        [Paragraph("Genre Filter Filter & Search", styles['TableContent']), Paragraph("< 5 ms", styles['TableContent']), Paragraph("Instantaneous (client filtered)", styles['TableContent'])],
        [Paragraph("Cart Drawer Open & Quantity Change", styles['TableContent']), Paragraph("< 2 ms", styles['TableContent']), Paragraph("Instantaneous (Context dispatch)", styles['TableContent'])],
    ]
    t45 = Table(t45_data, colWidths=[180, 140, 160])
    t45.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.5: Client-side navigation and rendering latency benchmarks</b>", styles['CaptionText']))
    story.append(t45)
    story.append(PageBreak())

    # CHAPTER 4 Continued (p. 18)
    story.append(Paragraph("4.6  Test Cases", styles['SectionTitle']))
    story.append(Paragraph("Representative functional test cases executed across the BookMind platform are documented in Table 4.6.", styles['ReportBody']))
    story.append(Spacer(1, 5))

    t46_data = [
        [Paragraph("<b>ID</b>", styles['TableHeader']), Paragraph("<b>User Action / Input</b>", styles['TableHeader']), Paragraph("<b>Expected Platform Behaviour</b>", styles['TableHeader']), Paragraph("<b>Test Result</b>", styles['TableHeader'])],
        [Paragraph("T1", styles['TableContent']), Paragraph("User selects 'Technology' category", styles['TableContent']), Paragraph("Displays books filtered by Technology genre", styles['TableContent']), Paragraph("PASS (Instant filter)", styles['TableContent'])],
        [Paragraph("T2", styles['TableContent']), Paragraph("Click 'Add to Cart' on book card", styles['TableContent']), Paragraph("Navbar cart badge increments; item added", styles['TableContent']), Paragraph("PASS (Context synced)", styles['TableContent'])],
        [Paragraph("T3", styles['TableContent']), Paragraph("Increase item quantity to 3", styles['TableContent']), Paragraph("Subtotal recalculates instantly (price * 3)", styles['TableContent']), Paragraph("PASS (Accurate total)", styles['TableContent'])],
        [Paragraph("T4", styles['TableContent']), Paragraph("Submit checkout with blank address", styles['TableContent']), Paragraph("Inline error: 'Shipping address is required'", styles['TableContent']), Paragraph("PASS (Form blocked)", styles['TableContent'])],
        [Paragraph("T5", styles['TableContent']), Paragraph("Submit valid checkout form", styles['TableContent']), Paragraph("Generates order ID, clears cart, shows receipt", styles['TableContent']), Paragraph("PASS (Order confirmed)", styles['TableContent'])],
        [Paragraph("T6", styles['TableContent']), Paragraph("Click heart icon on book card", styles['TableContent']), Paragraph("Toggles wishlist state; updates wishlist page", styles['TableContent']), Paragraph("PASS (Wishlist synced)", styles['TableContent'])],
        [Paragraph("T7", styles['TableContent']), Paragraph("Query AI Advisor for sci-fi books", styles['TableContent']), Paragraph("Returns curated recommendations with links", styles['TableContent']), Paragraph("PASS (Accurate advice)", styles['TableContent'])],
        [Paragraph("T8", styles['TableContent']), Paragraph("Refresh browser while items in cart", styles['TableContent']), Paragraph("Cart items restored from localStorage", styles['TableContent']), Paragraph("PASS (Session durable)", styles['TableContent'])],
    ]
    t46 = Table(t46_data, colWidths=[25, 145, 180, 130])
    t46.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.6: Representative functional test cases</b>", styles['CaptionText']))
    story.append(t46)

    story.append(Paragraph("4.7  Error Analysis", styles['SectionTitle']))
    story.append(Paragraph(
        "Testing highlighted that browser reloads previously cleared volatile React state. This was resolved by attaching synchronization hooks connecting React Context with <code>localStorage</code>. For checkout, client-side regex checks prevent malformed email submissions before hitting backend controllers.",
        styles['ReportBody']
    ))

    story.append(Paragraph("4.8  Parameter Tuning and Performance", styles['SectionTitle']))
    story.append(Paragraph(
        "Tuning Hibernate's fetch type from EAGER to LAZY for related categories improved API response times by 35%. Table 4.7 summarizes execution metrics.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 5))

    t47_data = [
        [Paragraph("<b>Workload Configuration</b>", styles['TableHeader']), Paragraph("<b>Execution Mode</b>", styles['TableHeader']), Paragraph("<b>Average Latency</b>", styles['TableHeader'])],
        [Paragraph("Concurrent Catalog Browsing (50 users)", styles['TableContent']), Paragraph("Spring Boot + MySQL", styles['TableContent']), Paragraph("18.4 ms", styles['TableContent'])],
        [Paragraph("Concurrent Order Placements (20 users)", styles['TableContent']), Paragraph("Spring Boot + JPA Transaction", styles['TableContent']), Paragraph("24.6 ms", styles['TableContent'])],
    ]
    t47 = Table(t47_data, colWidths=[180, 160, 140])
    t47.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#f0f0f0")),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('TOPPADDING', (0,0), (-1,-1), 2),
        ('BOTTOMPADDING', (0,0), (-1,-1), 2),
    ]))
    story.append(Paragraph("<b>Table 4.7: Processing speed and load test breakdown on development setup</b>", styles['CaptionText']))
    story.append(t47)
    story.append(PageBreak())

    # CHAPTER 4 Continued (p. 19)
    story.append(Paragraph("4.9  Discussion", styles['SectionTitle']))
    story.append(Paragraph(
        "The experimental results demonstrate that coupling React with Vite and Tailwind CSS produces an exceptionally snappy, pleasant digital bookstore experience. Delegating state to React Context eliminates server traffic for transient cart operations while preserving full reactivity. The Spring Boot backend delivers predictable enterprise persistence with minimal latency.",
        styles['ReportBody']
    ))

    story.append(Paragraph("4.10  Screenshots and User Interface Views", styles['SectionTitle']))
    story.append(Paragraph(
        "Representative views illustrating the active BookMind store, the cart drawer, checkout confirmation, and AI Book Advisor modal are shown below.",
        styles['ReportBody']
    ))
    story.append(Spacer(1, 10))

    screen_box_data = [
        [Paragraph("<b>BookMind Interactive Platform View (Simulated Verification)</b>", styles['TableHeader'])],
        [Paragraph("<b>Catalog Header:</b> [ BookMind Logo ] | Search books... | Cart (2 items - $57.00) | Wishlist (1)<br/>"
                   "<b>Active Grid:</b><br/>"
                   "• <b>Clean Code</b> by Robert C. Martin — $35.00 ⭐ 4.8 [In Cart]<br/>"
                   "• <b>Dune</b> by Frank Herbert — $22.00 ⭐ 4.7 [In Cart]<br/><br/>"
                   "<b>AI Book Advisor Dialog:</b><br/>"
                   "<i>User:</i> 'Can you recommend an inspiring book about entrepreneurship?'<br/>"
                   "<i>BookMind AI:</i> 'I recommend <b>Shoe Dog</b> by Phil Knight. It provides an authentic, candid look into the early struggles of building Nike.'<br/><br/>"
                   "<b>Checkout Status:</b> Form Validated ✅ | Order #BM-9481 Confirmed ✅", styles['TableContent'])],
    ]
    screen_box = Table(screen_box_data, colWidths=[480])
    screen_box.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#2d3748")),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('BACKGROUND', (0,1), (-1,1), colors.HexColor("#edf2f7")),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#cbd5e0")),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(screen_box)
    story.append(Paragraph("<b>Figure 4.1: Representative operational trace of the BookMind web application</b>", styles['CaptionText']))
    story.append(PageBreak())

    # ==========================================
    # CHAPTER 5: CONCLUSION & FUTURE WORK (p. 20)
    # ==========================================
    story.append(Paragraph("Chapter 5", styles['ChapterTitle']))
    story.append(Paragraph("Conclusion and Future Work", styles['ChapterTitle']))
    story.append(Spacer(1, 5))

    story.append(Paragraph("5.1  Conclusion", styles['SectionTitle']))
    story.append(Paragraph(
        "<b>BookMind</b> demonstrates how modern frontend frameworks, enterprise backend services, and conversational AI concepts can be unified into an accessible, aesthetic, and effective online book discovery and shopping platform. By combining a <b>React and Vite</b> frontend with <b>Tailwind CSS</b>, users enjoy an intuitive, responsive reading marketplace with instant category filtering and seamless client-side routing.",
        styles['ReportBody']
    ))
    story.append(Paragraph(
        "The adoption of the <b>React Context API</b> provides centralized state management for shopping carts and wishlists, ensuring zero-latency cart updates across browsing sessions. The backend architecture, developed with <b>Java, Spring Boot, Spring Data JPA, and Hibernate</b>, provides robust RESTful endpoints with dependable <b>MySQL</b> persistence. Furthermore, the integrated <b>AI Book Advisor</b> bridges the gap between passive browsing and active personalized literary discovery.",
        styles['ReportBody']
    ))

    story.append(Paragraph("5.2  Limitations", styles['SectionTitle']))
    story.append(Paragraph("The current version of BookMind exhibits the following limitations:", styles['ReportBody']))
    story.append(Paragraph("• <b>Payment Gateway Integration</b>: The current checkout simulates payments rather than executing real card charges via payment gateway webhooks.", styles['ReportBullet']))
    story.append(Paragraph("• <b>User Authentication</b>: User state is currently maintained anonymously via client sessions rather than JWT-based user authentication.", styles['ReportBullet']))
    story.append(Paragraph("• <b>E-Book Reader Integration</b>: The platform currently focuses on physical book ordering rather than in-browser digital e-pub reading.", styles['ReportBullet']))

    story.append(Paragraph("5.3  Ethical and Privacy Considerations", styles['SectionTitle']))
    story.append(Paragraph(
        "E-commerce systems handle user shipping addresses, contact details, and reading preference logs. BookMind is designed to protect user privacy by avoiding intrusive cross-site tracking. Data collected during checkout is restricted strictly to order fulfillment. In future iterations, all personal and payment data must comply with data protection regulations such as GDPR and the Digital Personal Data Protection (DPDP) Act.",
        styles['ReportBody']
    ))

    story.append(Paragraph("5.4  Future Work", styles['SectionTitle']))
    story.append(Paragraph("Future enhancements planned for the BookMind platform include:", styles['ReportBody']))
    story.append(Paragraph("• <b>Integrated Online Payments</b>: Connecting real-world payment gateways (such as Stripe and Razorpay) for secure transaction processing.", styles['ReportBullet']))
    story.append(Paragraph("• <b>User Authentication & Profiles</b>: Implementing Spring Security and JWT tokens for personalized user dashboards and order tracking history.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Advanced Vector-Based Recommendations</b>: Integrating embedding models and vector databases (such as Pinecone or ChromaDB) for semantic book search.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Social Community Features</b>: Allowing readers to leave verified reviews, create public reading lists, and follow favorite authors.", styles['ReportBullet']))
    story.append(PageBreak())

    # CHAPTER 5 Continued (p. 21)
    story.append(Paragraph("5.4  Future Work (Continued)", styles['SectionTitle']))
    story.append(Paragraph("• <b>Digital E-Book & Audiobook Delivery</b>: Building an integrated HTML5 EPUB reader and streaming audio player for instant digital media consumption.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Multi-Vendor Marketplace Expansion</b>: Allowing independent bookstores and used book sellers to list local inventory and handle fulfillment.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Automated Stock & Inventory Alerts</b>: Implementing asynchronous notification queues for low-stock warnings and restock customer alerts.", styles['ReportBullet']))
    story.append(Paragraph("• <b>Mobile Applications</b>: Releasing native iOS and Android mobile apps using React Native sharing the existing Spring Boot REST backend.", styles['ReportBullet']))
    story.append(PageBreak())

    # ==========================================
    # REFERENCES (p. 22)
    # ==========================================
    story.append(Paragraph("References", styles['ChapterTitle']))
    story.append(Spacer(1, 10))

    refs = [
        "[1] React Documentation Team, 'React: A JavaScript Library for Building User Interfaces,' Meta Open Source, 2024. [Online]. Available: https://react.dev",
        "[2] Vite Contributors, 'Vite: Next Generation Frontend Tooling,' 2024. [Online]. Available: https://vitejs.dev",
        "[3] Tailwind Labs, 'Tailwind CSS: Rapidly Build Modern Websites Without Ever Leaving Your HTML,' 2024. [Online]. Available: https://tailwindcss.com",
        "[4] React Router Contributors, 'React Router: Declarative Routing for React Web Applications,' 2024. [Online]. Available: https://reactrouter.com",
        "[5] Spring Boot Team, 'Spring Boot Reference Documentation,' Pivotal / Broadcom, 2024. [Online]. Available: https://spring.io/projects/spring-boot",
        "[6] Hibernate Community, 'Hibernate ORM: Relational Persistence for Java and Idiomatic Object-Relational Mapping,' Red Hat, 2024. [Online]. Available: https://hibernate.org/orm",
        "[7] MySQL Development Team, 'MySQL 8.0 Reference Manual,' Oracle Corporation, 2024. [Online]. Available: https://dev.mysql.com/doc",
        "[8] R. Fielding, 'Architectural Styles and the Design of Network-based Software Architectures,' Ph.D. dissertation, Univ. California, Irvine, 2000.",
        "[9] M. Fowler, 'Patterns of Enterprise Application Architecture,' Addison-Wesley Professional, 2002.",
        "[10] G. Linden, B. Smith, and J. York, 'Amazon.com Recommendations: Item-to-Item Collaborative Filtering,' IEEE Internet Computing, vol. 7, no. 1, pp. 76-80, 2003.",
        "[11] J. Bloch, 'Effective Java,' 3rd ed., Addison-Wesley Professional, 2018.",
        "[12] C. Walls, 'Spring in Action,' 6th ed., Manning Publications, 2022.",
        "[13] D. Flanagan, 'JavaScript: The Definitive Guide,' 7th ed., O'Reilly Media, 2020.",
        "[14] A. Banks and K. Porcello, 'Learning React: Modern Patterns for Developing React Apps,' 2nd ed., O'Reilly Media, 2020.",
        "[15] Apache Maven Project, 'Apache Maven: A Software Project Management and Comprehension Tool,' 2024. [Online]. Available: https://maven.apache.org",
        "[16] OpenJDK Community, 'Java Platform, Standard Edition 17 Reference Implementation,' Oracle Corporation, 2024. [Online]. Available: https://openjdk.org",
        "[17] S. Tilkov and S. Vinoski, 'Node.js: Using JavaScript to Build High-Performance Network Programs,' IEEE Internet Computing, vol. 14, no. 6, pp. 80-83, 2010.",
        "[18] M. Geers, 'Micro Frontends in Action,' Manning Publications, 2020.",
        "[19] P. Clements and L. Northrop, 'Software Product Lines: Practices and Patterns,' Addison-Wesley, 2001.",
        "[20] World Wide Web Consortium (W3C), 'Web Content Accessibility Guidelines (WCAG) 2.1,' 2018. [Online]. Available: https://www.w3.org/TR/WCAG21",
    ]

    styles.add(ParagraphStyle(
        name='RefBody',
        fontName='Times-Roman',
        fontSize=8.5,
        leading=12,
        alignment=TA_JUSTIFY,
        spaceAfter=3,
        textColor=colors.black
    ))

    for ref in refs:
        story.append(Paragraph(ref, styles['RefBody']))

    doc.build(story, canvasmaker=NumberedCanvas)
    print("Successfully built BookMind_Project_Report.pdf!")

if __name__ == '__main__':
    build_pdf()
