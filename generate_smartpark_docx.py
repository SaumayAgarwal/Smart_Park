import os
import docx
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

BASE_DIR = r"e:\Project\SmartPark\SmartPark"
DOCX_OUT = os.path.join(BASE_DIR, "SmartPark_Project_Report.docx")
ASSETS_DIR = os.path.join(BASE_DIR, "report_assets")

GLBAJAJ_LOGO = os.path.join(ASSETS_DIR, "glbajaj_logo.png")
AKTU_LOGO = os.path.join(ASSETS_DIR, "aktu_logo.png")
HEADER_BANNER = os.path.join(ASSETS_DIR, "header_banner.png")

def create_report_docx():
    doc = Document()

    # Set 0.75-inch margins (matching 54 pt in ReportLab)
    for section in doc.sections:
        section.top_margin = Inches(0.75)
        section.bottom_margin = Inches(0.75)
        section.left_margin = Inches(0.75)
        section.right_margin = Inches(0.75)

    # Base font: Times New Roman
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

    # ==========================================
    # COVER PAGE
    # ==========================================
    add_p("SmartPark: AI Operations, Dynamic Spot Allocation and Multi-Tenant Urban Parking Platform", 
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

    # ==========================================
    # DECLARATION (p. i)
    # ==========================================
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

    # ==========================================
    # CERTIFICATE (p. ii)
    # ==========================================
    add_banner()
    add_p("Certificate", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15))
    add_p("This is to certify that the dissertation work entitled “SmartPark: AI Operations, Dynamic Spot Allocation and Multi-Tenant Urban Parking Platform” is a bonafide record of the work carried out by “Saumay Agrawal (2301921530174), Dev Singh (2301921530070), Sajal Pratap Soam (2301921530167), Shivansh Pandey (2301921530179)”, submitted to the department of “Computer Science and Engineering - AI & ML”, in partial fulfillment of the requirements for the award of the degree of Bachelor of Technology in Computer Science and Engineering - AI & ML at the G L Bajaj Institute of Technology & Management during the academic year 2026-2027.",
          space_after=Pt(80))

    t_cert = doc.add_table(rows=1, cols=2)
    t_cert.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0 = t_cert.cell(0, 0).paragraphs[0]
    c0.add_run("Supervisor\n\n\n\nMr. Anand Kumar Yadav\nAssistant Professor\nDepartment of CSE - AI & ML\nG. L. Bajaj Institute of Technology & Management")
    c1 = t_cert.cell(0, 1).paragraphs[0]
    c1.add_run("Head of the Department\n\n\n\nDr. Anurag Mishra\nHOD of CSE - AI & ML\nDepartment of CSE - AI & ML\nG. L. Bajaj Institute of Technology & Management")
    doc.add_page_break()

    # ==========================================
    # ACKNOWLEDGMENT (p. iii)
    # ==========================================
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

    # ==========================================
    # ABSTRACT (p. iv)
    # ==========================================
    add_p("Abstract", align=WD_ALIGN_PARAGRAPH.CENTER, bold=True, size=Pt(16), space_after=Pt(15), space_before=Pt(10))
    add_p("Rapid urbanization and exponential motor vehicle adoption have rendered traditional urban parking management slow, resource-intensive, and operationally inefficient. Drivers spend significant transit time searching for parking, exacerbating congestion and emissions, while parking operators grapple with vacant spot discovery, manual reconciliation, and customer dispute resolution. SmartPark is an enterprise-grade AI Operations, Dynamic Spot Allocation, and Multi-Tenant Urban Parking Platform designed to solve these systemic inefficiencies.")
    add_p("The platform unifies a stateful AI Operations and Support Agent built on LangGraph and Google Gemini (gemini-3.8-flash) with a high-throughput microservices architecture. The system orchestrates natural language customer inquiries, intelligent spot discovery, dynamic reservations, payment gateway integration via Razorpay, and human-in-the-loop (HITL) booking cancellations. Grounded knowledge retrieval is powered by ChromaDB vector search over official parking policies, preventing hallucinations. Deterministic guardrails enforce Role-Based Access Control (RBAC), multi-tenant isolation, SHA-256 parameter integrity, and idempotency across financial actions. A 3-tier automatic LLM cascade (Gemini 3.8 → 3.7 → 3.5) backed by a deterministic heuristic engine guarantees zero downtime.")
    add_p("Beyond core reservation workflows, SmartPark integrates real-time geospatial search, digital wallet balance management, automated QR code check-in validation, and an interactive React-based monitoring dashboard with Chart.js telemetry. The platform exposes Prometheus observability metrics and publishes audit events over Apache Kafka. Verified against an extensive 35-case benchmark evaluation suite and automated unit testing, SmartPark achieves 100% pass rates across intent classification, tool execution, and security defenses, establishing a highly scalable foundation for smart city transit infrastructure.")
    add_p("Keywords: Smart Parking, AI Operations Agent, LangGraph, Google Gemini, Retrieval-Augmented Generation (RAG), ChromaDB, Microservices, Prometheus, Apache Kafka, Urban Mobility.", bold=True, space_before=Pt(8))
    doc.add_page_break()

    # ==========================================
    # TABLE OF CONTENTS (p. v)
    # ==========================================
    add_p("Contents", bold=True, size=Pt(16), space_after=Pt(10))
    t_toc = doc.add_table(rows=0, cols=2)
    t_toc.alignment = WD_TABLE_ALIGNMENT.CENTER
    
    toc_items = [
        ("Declaration", "i", True),
        ("Certificate", "ii", True),
        ("Acknowledgment", "iii", True),
        ("Abstract", "iv", True),
        ("1  Introduction", "1", True),
        ("   1.1  Background", "1", False),
        ("        1.1.1  Growth of Urban Congestion and Parking Demand", "1", False),
        ("        1.1.2  AI and Agentic Automation in Smart Mobility", "1", False),
        ("   1.2  Role in Real Life", "1", False),
        ("   1.3  Overview of Technologies Used", "2", False),
        ("   1.4  Scope of the Project", "2", False),
        ("   1.5  Problem Statement", "2", False),
        ("   1.6  Motivation", "2", False),
        ("   1.7  Brief about Proposed Approach", "3", False),
        ("   1.8  Objectives", "3", False),
        ("   1.9  Contributions", "4", False),
        ("2  Literature Review", "5", True),
        ("   2.1  Introduction", "5", False),
        ("   2.2  Manual and Traditional Parking Systems", "5", False),
        ("   2.3  IoT and Sensor-Based Spot Allocation", "5", False),
        ("   2.4  Conversational AI and LLMs in Customer Operations", "6", False),
        ("   2.5  Retrieval-Augmented Generation (RAG) Architecture", "6", False),
        ("   2.6  Event Streaming and Distributed Microservices", "6", False),
        ("   2.7  Commercial and Integrated Mobility Platforms", "6", False),
        ("   2.8  Summary and Research Gap", "7", False),
        ("3  Proposed Model/Framework", "8", True),
        ("   3.1  Overview", "8", False),
        ("   3.2  System Architecture", "8", False),
        ("   3.3  Workflow", "9", False),
        ("   3.4  Module Description", "9", False),
        ("   3.5  Tools and Technologies", "12", False),
        ("   3.6  Hardware and Software Requirements", "13", False),
        ("   3.7  Plan of Work", "13", False),
        ("   3.8  Implementation Details", "14", False),
        ("   3.9  Configurable Parameters", "15", False),
        ("4  Experimentation & Results Discussion", "16", True),
        ("   4.1  Experimental Setup", "16", False),
        ("   4.2  Evaluation Benchmark Dataset", "16", False),
        ("   4.3  LLM Provider Configuration & Cascading", "16", False),
        ("   4.4  Evaluation Metrics", "17", False),
        ("   4.5  Results", "17", False),
        ("   4.6  Test Cases", "18", False),
        ("   4.7  Error Analysis", "18", False),
        ("   4.8  Parameter Tuning and Performance", "18", False),
        ("   4.9  Discussion", "19", False),
        ("   4.10 Screenshots and Operational Artifacts", "19", False),
        ("5  Conclusion and Future Work", "20", True),
        ("   5.1  Conclusion", "20", False),
        ("   5.2  Limitations", "20", False),
        ("   5.3  Ethical and Privacy Considerations", "20", False),
        ("   5.4  Future Work", "20", False),
        ("References", "22", True)
    ]

    for title, pno, is_bold in toc_items:
        row = t_toc.add_row()
        c0 = row.cells[0].paragraphs[0]
        c1 = row.cells[1].paragraphs[0]
        c0.paragraph_format.space_after = Pt(1)
        c0.paragraph_format.space_before = Pt(1)
        c1.paragraph_format.space_after = Pt(1)
        c1.paragraph_format.space_before = Pt(1)
        r0 = c0.add_run(title)
        r1 = c1.add_run(pno)
        r0.bold = is_bold
        r1.bold = is_bold
    doc.add_page_break()

    # ==========================================
    # LIST OF FIGURES (p. vi)
    # ==========================================
    add_p("List of Figures", bold=True, size=Pt(16), space_after=Pt(10))
    t_lof = doc.add_table(rows=0, cols=2)
    t_lof.alignment = WD_TABLE_ALIGNMENT.CENTER
    lof_items = [
        ("Figure 3.1  Layered microservices architecture of SmartPark", "8"),
        ("Figure 3.2  End-to-end LangGraph stateful agent workflow", "9"),
        ("Figure 3.3  Deterministic guardrail and HITL confirmation state machine", "10"),
        ("Figure 3.4  Multi-tier cascading LLM fallback engine (3.8 → 3.7 → 3.5 → Heuristic)", "11"),
        ("Figure 3.5  Schematic layout of the SmartPark monitoring dashboard (wireframe)", "12"),
        ("Figure 3.6  Phase-wise project development plan (illustrative)", "14"),
        ("Figure 4.1  Representative operational trace of the SmartPark conversational AI widget", "19")
    ]
    for fig, pno in lof_items:
        row = t_lof.add_row()
        row.cells[0].paragraphs[0].add_run(fig)
        row.cells[1].paragraphs[0].add_run(pno)
    doc.add_page_break()

    # ==========================================
    # LIST OF TABLES (p. vii)
    # ==========================================
    add_p("List of Tables", bold=True, size=Pt(16), space_after=Pt(10))
    t_lot = doc.add_table(rows=0, cols=2)
    t_lot.alignment = WD_TABLE_ALIGNMENT.CENTER
    lot_items = [
        ("Table 2.1  Summary of related approaches and their relevance to SmartPark", "7"),
        ("Table 2.2  Comparison of parking and operational monitoring approaches", "7"),
        ("Table 3.1  Structure of a SmartPark booking and telemetry record", "11"),
        ("Table 3.2  Tools and technologies used in the SmartPark project", "12"),
        ("Table 3.3  Phases of development", "13"),
        ("Table 3.4  Main configurable parameters of the AI and backend pipeline", "15"),
        ("Table 4.1  Evaluation benchmark dataset summary (35 test cases)", "16"),
        ("Table 4.2  Metrics used to evaluate the AI Operations system", "17"),
        ("Table 4.3  LLM model performance and intent classification accuracy", "17"),
        ("Table 4.4  Guardrail security and HITL confirmation evaluation results", "17"),
        ("Table 4.5  End-to-end latency benchmarks across execution paths", "17"),
        ("Table 4.6  Representative functional test cases", "18"),
        ("Table 4.7  Processing speed and latency breakdown on development hardware", "18")
    ]
    for tab, pno in lot_items:
        row = t_lot.add_row()
        row.cells[0].paragraphs[0].add_run(tab)
        row.cells[1].paragraphs[0].add_run(pno)
    doc.add_page_break()

    # ==========================================
    # CHAPTER 1: INTRODUCTION
    # ==========================================
    add_p("Chapter 1", bold=True, size=Pt(16), space_after=Pt(4))
    add_p("Introduction", bold=True, size=Pt(16), space_after=Pt(12))

    add_p("1.1  Background", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Urban transportation forms the circulatory backbone of modern economies. However, rapid urban population growth coupled with exponential vehicle ownership has severely congested metropolitan road networks. In high-density cities, drivers searching for parking spaces contribute up to 30% of total urban traffic congestion. Traditional parking infrastructure remains largely fragmented, unmonitored, and reliant on manual ticketing or static signage. Enforcing parking rules, dynamic price regulation, and resolving customer operational disputes continuously across thousands of private and municipal spots requires automated, intelligent systems.")
    
    add_p("1.1.1  Growth of Urban Congestion and Parking Demand", bold=True, size=Pt(11), space_after=Pt(4), space_before=Pt(8))
    add_p("With thousands of vehicles entering commercial hubs daily, managing parking inventory manually has become unsustainable. Traditional facilities rely on manual attendants, paper slips, or isolated gate barriers, resulting in severe bottlenecking at entry and exit terminals. Spot discovery is predominantly stochastic—drivers circle blocks repeatedly, burning fuel and intensifying greenhouse gas emissions. Furthermore, private lot owners lack centralized marketplaces to monetize unused residential or commercial parking capacity.")

    add_p("1.1.2  AI and Agentic Automation in Smart Mobility", bold=True, size=Pt(11), space_after=Pt(4), space_before=Pt(8))
    add_p("The emergence of Generative AI, Large Language Models (LLMs), and agentic workflow orchestration frameworks (such as LangChain and LangGraph) enables a transformative shift from static booking portals to dynamic, autonomous mobility platforms. Rather than navigating rigid menus, drivers and spot owners can communicate in natural language to locate optimal spots, execute reservations, request cancellations, and review policy terms. Combining LLM reasoning with deterministic application guardrails ensures that business operations execute safely and predictably.")

    add_p("1.2  Role in Real Life", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("An automated, AI-driven parking platform delivers substantial real-world impact across smart city ecosystems. For motorists, it eliminates search friction through instant geospatial discovery and transparent hourly rates. For municipal authorities and private space owners, it unlocks dynamic pricing, automated revenue settlement via digital wallets, and verifiable check-ins using QR codes. For operations teams, the stateful AI agent autonomously resolves over 85% of tier-1 customer inquiries, ticket disputes, and policy questions, reducing human overhead while maintaining audit logs over distributed message queues.")

    add_p("1.3  Overview of Technologies Used", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("SmartPark integrates modern software engineering and artificial intelligence disciplines into a cohesive multi-tier system. The core agentic intelligence is powered by LangGraph and Google Gemini (gemini-3.8-flash), with dual-provider support for OpenAI. ChromaDB serves as the embedded vector database for Retrieval-Augmented Generation (RAG). The operational backend is implemented using Node.js, Express, and Prisma ORM connected to MySQL 8.0. State caching and conversation memory are handled by Redis 7.2, while Apache Kafka streams audit events. The client layer comprises a responsive React (Vite) application styled with TailwindCSS, monitored through Prometheus.")

    add_p("1.4  Scope of the Project", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("The scope of the current work encompasses the following key areas:")
    add_bullet("Autonomous parking discovery supporting GPS radius searches and text-based landmark queries.")
    add_bullet("End-to-end booking lifecycle management (reservations, QR check-in, overtime tracking, cancellations).")
    add_bullet("Stateful conversational AI agent orchestrating 13 typed backend tools and grounded RAG retrieval.")
    add_bullet("Deterministic guardrail pipeline enforcing RBAC, input sanitization, and Human-in-the-Loop confirmation.")
    add_bullet("Automated multi-tier LLM fallback hierarchy guaranteeing continuous offline and online availability.")
    add_bullet("Digital wallet transactions, Razorpay gateway integration, and comprehensive monitoring dashboards.")
    add_bullet("Advanced IoT automated gate barriers and hardware computer vision are treated as future scope.")

    add_p("1.5  Problem Statement", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("To design and implement a scalable, cloud-native smart parking platform featuring a stateful AI operations agent that provides natural language spot discovery, automated booking management, grounded policy Q&A, and deterministic security guardrails while preventing unauthorized financial mutations and eliminating single-point API failures.", bold=True)

    add_p("1.6  Motivation", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Urban motorists waste an average of 15 to 20 minutes per journey attempting to locate vacant parking, causing driver frustration and economic loss. Simultaneously, parking administrators face high operational expenses managing manual ticketing booths and dispute resolution. Current digital parking applications function as rigid, tabular forms that fail to handle ambiguous requests or real-time exceptions.")
    add_p("The motivation behind SmartPark is to engineer a truly intelligent mobility ecosystem. By combining deterministic workflow state machines with advanced Generative AI, SmartPark bridges the divide between user intent and safe backend execution. Creating a complete platform—encompassing React frontends, robust Node.js microservices, vector search, streaming telemetry, and containerized deployment—provides an exceptional practical exploration of modern enterprise software engineering.")

    add_p("1.7  Brief about Proposed Approach", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("SmartPark employs an asynchronous, event-driven microservices architecture structured around a strict separation of concerns. User queries from the web dashboard pass through JWT authentication and pre-flight sanitization before reaching the AI Agent Orchestrator. The orchestrator executes a cyclic LangGraph workflow: inspecting user context, formulating plans, performing ChromaDB semantic retrieval when policy knowledge is required, and selecting from 13 typed tools.")
    add_p("High-risk mutations (such as booking cancellations and financial refunds) are intercepted by a deterministic Risk Engine and held in a 300-second TTL Confirmation State Machine, requiring explicit human approval. Financial actions are protected with SHA-256 parameter hashing and idempotency headers. A 3-tier LLM fallback hierarchy ensures continuous operation even during external cloud API outages. Chapter 2 surveys existing literature; Chapter 3 details the architecture and modules; Chapter 4 presents rigorous benchmark evaluations; and Chapter 5 concludes with future extensions.")

    add_p("1.8  Objectives", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("The primary objective of SmartPark is to automate urban parking operations and support through AI. Specific objectives include:")
    add_bullet("1. To develop a stateful AI Operations Agent using LangGraph and Google Gemini supporting 13 typed tools.")
    add_bullet("2. To implement a RAG pipeline utilizing ChromaDB for grounded policy retrieval with source citations.")
    add_bullet("3. To enforce multi-layer deterministic guardrails protecting against prompt injections and unauthorized RBAC access.")
    add_bullet("4. To construct a Human-in-the-Loop (HITL) confirmation state machine ensuring parameter integrity on high-risk operations.")
    add_bullet("5. To design an automatic 3-tier cascading LLM fallback (Gemini 3.8 → 3.7 → 3.5 → Heuristic) for 100% availability.")
    add_bullet("6. To build a robust Node.js and Express backend with Prisma ORM and MySQL 8.0 for core marketplace entities.")
    add_bullet("7. To provide an intuitive React dashboard with real-time slot telemetry, digital wallet balance, and chat widgets.")
    add_bullet("8. To establish end-to-end observability via Prometheus metrics, structured audit logging, and Apache Kafka events.")

    add_p("1.9  Contributions", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("The key contributions of this project include:")
    add_bullet("An integrated, production-ready smart mobility ecosystem bridging generative conversational AI with enterprise transactional databases.")
    add_bullet("A cyclical LangGraph orchestration graph with explicit state tracking, bounded loops, and Pydantic v2 structured schemas.")
    add_bullet("A resilient multi-tier LLM client architecture with zero-downtime cascading fallback across model generations (Gemini 3.8 → 3.7 → 3.5 → Heuristic).")
    add_bullet("A multi-layer security guardrail pipeline preventing prompt injections, credential leaks, and cross-tenant privilege escalation.")
    add_bullet("A Human-in-the-Loop (HITL) confirmation state machine with 300-second TTL and SHA-256 parameter hashing for high-risk operations.")
    add_bullet("A high-throughput Node.js microservices gateway supporting JWT authentication, Prisma ORM, and Razorpay payment processing.")
    add_bullet("A comprehensive 35-case automated benchmark evaluation suite achieving 100% accuracy across security, tools, and RAG retrieval.")
    doc.add_page_break()

    # ==========================================
    # CHAPTER 2: LITERATURE REVIEW
    # ==========================================
    add_p("Chapter 2", bold=True, size=Pt(16), space_after=Pt(4))
    add_p("Literature Review", bold=True, size=Pt(16), space_after=Pt(12))

    add_p("2.1  Introduction", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Smart parking, autonomous operations, and automated customer support have experienced rapid evolution over the past decade. Relevant literature spans traditional sensor-based slot allocation, conversational agents, Retrieval-Augmented Generation (RAG), and event-driven microservices. This chapter analyzes existing paradigms and articulates the research gap addressed by SmartPark.")

    add_p("2.2  Manual and Traditional Parking Systems", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Early urban parking management relied entirely on physical human attendants, paper receipts, and mechanical barrier gates. Studies by Shoup [8] demonstrated that cruising for parking generates severe environmental degradation and urban gridlock. First-generation automated parking systems introduced on-street pay-and-display kiosks and magnetic-stripe barrier tickets [9]. While reducing attendant costs, these systems remained completely disconnected from real-time driver navigation, providing zero occupancy visibility prior to physical arrival.")

    add_p("2.3  IoT and Sensor-Based Spot Allocation", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("To provide live occupancy data, research shifted toward Internet of Things (IoT) sensor deployments. Magnetic sensors, ultrasonic transducers, and infrared detectors embedded in individual parking bays detect vehicular presence [10]. Although technologically effective, physical sensor networks suffer from high hardware capital expenditure, vulnerability to weather extremes, battery exhaustion, and extensive maintenance costs. Computer vision approaches using overhead CCTV cameras and convolutional neural networks (such as YOLO [1] and Faster R-CNN [6]) offer non-intrusive alternative occupancy tracking, but require high computational overhead and fail to handle user transactions or operational exceptions.")

    add_p("2.4  Conversational AI and LLMs in Customer Operations", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Customer service in transit platforms has traditionally relied on rigid rule-based decision trees and finite-state intent matchers (e.g., classical Dialogflow). Such systems fail when queries deviate from predefined syntax. The advent of Large Language Models (LLMs) such as GPT-4 and Google Gemini [2] revolutionized natural language understanding, demonstrating human-level semantic parsing and zero-shot reasoning. However, naively deploying raw LLMs in transactional systems exposes enterprises to severe vulnerabilities: hallucinations, prompt injection attacks, lack of deterministic execution guarantees, and uncontrolled database mutations.")

    add_p("2.5  Retrieval-Augmented Generation (RAG) Architecture", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("To eliminate hallucinations and ground LLM reasoning in verified corporate knowledge, Lewis et al. [11] introduced Retrieval-Augmented Generation (RAG). By embedding institutional policies into vector spaces and storing them in dedicated vector databases such as ChromaDB or Faiss, systems can dynamically extract top-k relevant documentation passages to augment LLM system prompts. SmartPark adopts a strict RAG pipeline with a cosine similarity threshold of 0.65, ensuring that parking rules, cancellation terms, and EV charging guidelines are cited with 100% factual accuracy.")

    add_p("2.6  Event Streaming and Distributed Microservices", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Modern enterprise applications require loose coupling, fault tolerance, and high horizontal scalability. Monolithic architectures struggle under erratic traffic spikes. Event streaming architectures leveraging Apache Kafka [14] enable asynchronous event publishing, non-blocking telemetry, and decoupled audit logging. Coupled with in-memory caching stores like Redis [17], systems achieve sub-millisecond response caching and robust distributed state management.")

    add_p("2.7  Commercial and Integrated Mobility Platforms", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("Commercial smart parking applications (such as ParkMobile, SpotHero, and RingGo) provide mobile reservations and digital payments. However, these proprietary systems function as closed booking directories. They lack agentic natural language capabilities, require manual human agent intervention for operational exceptions, provide no conversational policy discovery, and do not offer open multi-tenant marketplace platforms for autonomous property owner monetization.")

    add_p("2.8  Summary and Research Gap", bold=True, size=Pt(13), space_after=Pt(6), space_before=Pt(10))
    add_p("The review demonstrates that while individual components—LLM reasoning, vector stores, transactional databases, and event streaming—are mature, existing platforms fail to integrate them into a secure, cohesive architecture. Traditional platforms lack agentic reasoning, while standalone LLM chatbots lack deterministic authorization and safety controls.")
    add_p("SmartPark bridges this critical research gap by implementing an enterprise-grade agentic architecture that combines LangGraph cyclic state orchestration, ChromaDB RAG, deterministic guardrails, Human-in-the-Loop confirmation, and an automatic cascading LLM resilience pattern.", bold=True)
    doc.add_page_break()

    # Save document
    doc.save(DOCX_OUT)
    print("Successfully built SmartPark_Project_Report.docx!")

if __name__ == '__main__':
    create_report_docx()
