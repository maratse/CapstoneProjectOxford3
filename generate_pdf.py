import os
import base64
import requests
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

def ensure_images():
    if not os.path.exists('task_sequence.png'):
        print("Fetching missing task_sequence.png...")
        task_sequence = """%%{init: {'theme': 'default'}}%%
sequenceDiagram
    autonumber
    participant Frontend as Web Form / Client
    participant API as FastAPI App
    participant DB as Managed MySQL DB
    participant Worker as Background Task (async)

    Frontend->>API: POST /api/swarms/report (lat, lon)
    API->>API: Check Weather Conditions
    API->>DB: INSERT Swarm (swarm_status=1 'active', assigned_catcher_id=0)
    API->>Worker: Spin off background task: auto_transition_swarm_task(swarm_id)
    API-->>Frontend: HTTP 200 OK (Return swarm_id)
    Note over Worker: Background task sleeps for 180 seconds

    alt Catcher claims swarm within 180s
        Note over DB: Catcher ID 5 is assigned
    else Timeout (180s elapsed)
        Worker->>DB: SELECT assigned_catcher_id FROM swarms WHERE id=swarm_id
        DB-->>Worker: Return assigned_catcher_id (0)
        Worker->>DB: UPDATE swarms SET swarm_status=3 ('adminreview') WHERE id=swarm_id
        Note over Worker: Swarm auto-escalated successfully
    end
"""
        graphbytes = task_sequence.encode("utf8")
        base64_string = base64.b64encode(graphbytes).decode("ascii")
        url = f"https://mermaid.ink/img/{base64_string}?type=png&bgColor=FFFFFF"
        response = requests.get(url)
        if response.status_code == 200:
            with open("task_sequence.png", "wb") as f:
                f.write(response.content)

def build_architecture_pdf(pdf_filename):
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        rightMargin=40, leftMargin=40,
        topMargin=40, bottomMargin=40
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle', parent=styles['Heading1'], fontSize=24, leading=28,
        textColor=colors.HexColor('#d35400'), spaceAfter=12, alignment=1
    )
    section_style = ParagraphStyle(
        'DocSection', parent=styles['Heading2'], fontSize=16, leading=20,
        textColor=colors.HexColor('#2c3e50'), spaceBefore=18, spaceAfter=10
    )
    body_style = ParagraphStyle(
        'DocBody', parent=styles['Normal'], fontSize=10, leading=14,
        textColor=colors.HexColor('#34495e'), spaceAfter=8
    )

    story = []
    story.append(Paragraph("Bee Swarm Manager", title_style))
    story.append(Paragraph("System Architecture & Data Flow Documentation", ParagraphStyle('Subtitle', parent=title_style, fontSize=14, leading=18, textColor=colors.HexColor('#7f8c8d'))))
    story.append(Spacer(1, 20))

    story.append(Paragraph("1. High-Level Architecture Flowchart", section_style))
    story.append(Paragraph("The following diagram outlines the routing path of a bee swarm report submitted via the Web Frontend, how it is evaluated by our FastAPI (BeeAdmin) weather rules, preserved in the DigitalOcean Managed MySQL Database, and dispatched to the background orchestration process.", body_style))
    story.append(Spacer(1, 10))
    if os.path.exists('ArchitectureFlow.png'):
        story.append(Image('ArchitectureFlow.png', width=450, height=360))
    else:
        story.append(Paragraph("<i>[High-Level Flowchart Image Not Found]</i>", body_style))
    story.append(PageBreak())

    story.append(Paragraph("2. Background Auto-Transition Sequence Diagram", section_style))
    story.append(Paragraph("This chronological sequence details the lifecycle of the asynchronous auto-escalation worker. If a dispatched swarm alert is not claimed by an eligible catcher within 180 seconds, the background worker automatically updates the persistent state in MySQL to 'adminreview' (status code 3).", body_style))
    story.append(Spacer(1, 10))
    if os.path.exists('task_sequence.png'):
        story.append(Image('task_sequence.png', width=450, height=450))
    else:
        story.append(Paragraph("<i>[Task Sequence Diagram Image Not Found]</i>", body_style))
    story.append(PageBreak())

    story.append(Paragraph("3. Database Schema & Entity Relationships", section_style))
    story.append(Paragraph("Below is the database topology deployed to DigitalOcean Managed MySQL, visualizing how lookups (`swarm_status` and `catcher_status`) enforce data integrity constraints across our main transactional tables.", body_style))
    story.append(Spacer(1, 15))
    if os.path.exists('database_diagram.png'):
        story.append(Image('database_diagram.png', width=450, height=300))
    else:
        story.append(Paragraph("<i>[Database Schema Diagram Image Not Found]</i>", body_style))

    doc.build(story)
    print(f"\u2705 Successfully generated PDF: {pdf_filename}")

if __name__ == '__main__':
    ensure_images()
    print("Regenerating the Architecture PDF via automated script...")
    build_architecture_pdf('Architecture_Complete.pdf')
