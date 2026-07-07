import datetime
from sqlalchemy.orm import Session
from .models import Ticket, Attachment, Prediction, Resolution, Feedback

def seed_database(db: Session):
    # Check if there are already tickets
    if db.query(Ticket).count() > 0:
        return
        
    print("Seeding database with sample tickets...")
    
    # 1. High-confidence Network ticket
    t1 = Ticket(
        company="Enterprise A",
        user="john.doe@enterprise-a.com",
        title="VPN Connection Failure - Cisco Client error",
        description="I am unable to connect to the corporate network via Cisco Secure Client. It shows 'unsuccessful domain name resolution'. Please help.",
        priority="High",
        status="Resolved",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=2),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(days=2)
    )
    db.add(t1)
    db.flush() # get ticket_id
    
    p1 = Prediction(
        ticket_id=t1.ticket_id,
        category="Network",
        subcategory="VPN",
        confidence=0.85,
        severity="High",
        priority="High",
        original_text=t1.title + " " + t1.description,
        normalized_text=t1.title + " " + t1.description,
        language="English"
    )
    db.add(p1)
    
    r1 = Resolution(
        ticket_id=t1.ticket_id,
        kb_article="KB-101: VPN Connection Failure & DNS Resolution Error",
        llm_answer="Based on ticket analysis, here is the suggested solution:\n\n**Root Cause Analysis:**\nIdentified Cisco VPN connectivity failure due to DNS/network configuration issues.\n\n**Step-by-Step Resolution:**\n1. Open Command Prompt as Administrator.\n2. Release and renew your IP address: `ipconfig /release` then `ipconfig /renew`.\n3. Flush the DNS resolver cache: `ipconfig /flushdns`.\n4. Restart the DHCP Client service.\n5. Try connecting to the VPN again."
    )
    db.add(r1)
    
    f1 = Feedback(
        ticket_id=t1.ticket_id,
        accepted=True,
        rating=5,
        comments="Flushing DNS resolved the issue instantly. Thanks!"
    )
    db.add(f1)

    # 2. Poorly written ticket (needs escalation)
    t2 = Ticket(
        company="Global Corp",
        user="sarah.s@globalcorp.com",
        title="vnp conectin issue internit ok",
        description="my vnp conection is fail but internit is work ok. please look fast.",
        priority="Medium",
        status="Escalated",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(days=1),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(days=1)
    )
    db.add(t2)
    db.flush()
    
    p2 = Prediction(
        ticket_id=t2.ticket_id,
        category="Network",
        subcategory="VPN",
        confidence=0.68, # <80% confidence
        severity="Medium",
        priority="Medium",
        original_text=t2.title + " " + t2.description,
        normalized_text="vpn connecting issue internet ok. my vpn connection is failing but internet is working ok. please look fast.",
        language="English"
    )
    db.add(p2)
    
    r2 = Resolution(
        ticket_id=t2.ticket_id,
        kb_article="KB-101: VPN Connection Failure & DNS Resolution Error",
        llm_answer="No auto-resolution suggestions could be verified with high confidence.\nSuggested article: KB-101.",
        engineer_answer="Verified client log, restarted Cisco Secure Client service, and reassigned a fresh IP address. Resolved."
    )
    db.add(r2)
    
    # 3. Screenshot ticket (represented with attachment)
    t3 = Ticket(
        company="Startup Inc",
        user="dev.guy@startup.com",
        title="Laptop crash - Screen error",
        description="Please check the attached screenshot of the error screen that keeps popping up. Laptop boots and crashes after 5 minutes.",
        priority="Critical",
        status="Resolved",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=6),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=6)
    )
    db.add(t3)
    db.flush()
    
    att3 = Attachment(
        ticket_id=t3.ticket_id,
        type="Image",
        path="bsod_screenshot.png",
        ocr_text="UNEXPECTED_KERNEL_MODE_TRAP\n*** STOP: 0x0000007F (0x00000008, 0x00000000)"
    )
    db.add(att3)
    
    p3 = Prediction(
        ticket_id=t3.ticket_id,
        category="Hardware",
        subcategory="Laptop",
        confidence=0.88,
        severity="Critical",
        priority="Critical",
        original_text=t3.title + " " + t3.description,
        normalized_text=t3.title + " " + t3.description + " UNEXPECTED_KERNEL_MODE_TRAP STOP: 0x0000007F",
        language="English"
    )
    db.add(p3)
    
    r3 = Resolution(
        ticket_id=t3.ticket_id,
        kb_article="KB-103: Windows Blue Screen (BSOD) Unexpected Kernel Mode Trap",
        llm_answer="Based on ticket analysis of the screenshot OCR:\n\n**Root Cause Analysis:**\nIdentified BSOD Unexpected Kernel Mode Trap (0x0000007F).\n\n**Step-by-Step Resolution:**\n1. Run Windows Memory Diagnostic tool to scan RAM errors.\n2. Reinstall/Update graphics and chipset drivers in safe mode.\n3. Run `sfc /scannow` in Admin Command Prompt."
    )
    db.add(r3)
    
    # 4. Active Directory login failure (needs escalation)
    t4 = Ticket(
        company="Retail Brands",
        user="clerk@retailbrands.com",
        title="Cannot sign in to Outlook mailbox",
        description="I am getting an error code 500121 when signing in to Outlook on my workstation. It keeps looping on verification code screen.",
        priority="High",
        status="Escalated",
        created_at=datetime.datetime.utcnow() - datetime.timedelta(hours=2),
        updated_at=datetime.datetime.utcnow() - datetime.timedelta(hours=2)
    )
    db.add(t4)
    db.flush()
    
    p4 = Prediction(
        ticket_id=t4.ticket_id,
        category="Software",
        subcategory="Login Failure",
        confidence=0.78,
        severity="High",
        priority="High",
        original_text=t4.title + " " + t4.description,
        normalized_text=t4.title + " " + t4.description,
        language="English"
    )
    db.add(p4)
    
    r4 = Resolution(
        ticket_id=t4.ticket_id,
        kb_article="KB-104: Office 365 MFA & Azure Active Directory Login Failure",
        llm_answer="No auto-resolution suggestions could be verified with high confidence.\nSuggested article: KB-104."
    )
    db.add(r4)

    db.commit()
    print("Database seeding completed.")
