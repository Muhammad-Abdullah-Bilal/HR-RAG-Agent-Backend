import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

# Create output directory for PDFs
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

DEPARTMENTS_DATA = {
    "HR": {
        "title": "ABC Solutions - Human Resources Policies",
        "filename": "hr_policy.pdf",
        "sections": [
            ("1. Annual and Sick Leave Policy", 
             "Employees at ABC Solutions are entitled to 20 days of paid annual leave per calendar year. "
             "Annual leave requests must be submitted through the HR Portal at least two weeks in advance and approved by the line manager. "
             "Unused annual leave up to 5 days can be carried over to the next calendar year, but must be utilized before March 31st. "
             "Employees are also eligible for 10 days of paid sick leave per year. A medical certificate is required for sick leave exceeding 3 consecutive days."),
            ("2. Parental and Maternity Leave",
             "ABC Solutions supports new parents with comprehensive parental leave. Maternity leave is provided for 12 weeks fully paid, "
             "which can be taken up to 4 weeks before the expected date of delivery. Paternity leave is provided for 2 weeks fully paid "
             "to be utilized within 6 months of the child's birth. Parental leave extensions are available as unpaid leave for up to an additional 12 weeks with executive approval."),
            ("3. Code of Professional Conduct",
             "All employees must maintain professional conduct in the workplace and digital communication. "
             "ABC Solutions enforces a strict anti-harassment policy. Any form of discrimination or bullying based on race, gender, religion, "
             "or orientation will result in immediate disciplinary action up to termination. Dress code is business casual from Monday to Thursday, and casual on Fridays."),
            ("4. Performance Reviews and Appraisals",
             "Performance evaluations occur bi-annually, in June and December. Employees are rated on a scale of 1 to 5: "
             "1 (Unsatisfactory), 2 (Needs Improvement), 3 (Meets Expectations), 4 (Exceeds Expectations), and 5 (Outstanding). "
             "Annual salary increments and performance bonuses are directly tied to these ratings. Self-evaluation is mandatory before the review meeting.")
        ]
    },
    "IT": {
        "title": "ABC Solutions - Information Technology Guidelines",
        "filename": "it_policy.pdf",
        "sections": [
            ("1. Workstation and Equipment Allocation",
             "ABC Solutions provides employees with necessary hardware, including laptops, monitors, and peripherals. "
             "Standard laptops are replaced every 3 years. Any issues with hardware must be logged via the IT Service Desk. "
             "Employees must not install unauthorized third-party software on company-owned devices. "
             "Personal devices may not connect to the internal network without explicit IT approval and installation of the company's security agent."),
            ("2. Password and Authentication Policy",
             "All corporate accounts must be secured with strong passwords. Passwords must be at least 12 characters long and contain "
             "a mix of uppercase letters, lowercase letters, numbers, and special characters. Passwords must be changed every 90 days. "
             "Multi-factor authentication (MFA) is mandatory for all access including email, HR systems, and VPN. "
             "Sharing passwords or corporate account credentials with anyone, including colleagues or family members, is strictly prohibited."),
            ("3. VPN and Remote Access Security",
             "Remote work requires connecting through the official ABC Solutions VPN. Employees are prohibited from using public, "
             "unsecured Wi-Fi networks without an active VPN connection. When working remotely, screens must be locked when away from the workstation. "
             "Any suspected security incidents, phishing emails, or lost/stolen hardware must be reported immediately to security@abcsolutions.com."),
            ("4. Software Licenses and Access Control",
             "Software licenses are managed centrally by the IT department. Requesting new software licenses requires manager approval "
             "and must be submitted via the IT Service Catalog. Standard tools like Slack, Zoom, and Microsoft 365 are auto-provisioned upon onboarding. "
             "Access to databases, servers, and cloud resources is strictly governed by the principle of least privilege.")
        ]
    },
    "Finance": {
        "title": "ABC Solutions - Finance & Payroll Regulations",
        "filename": "finance_policy.pdf",
        "sections": [
            ("1. Payroll Cycle and Tax Documents",
             "Salaries are processed monthly and credited to employee bank accounts on the 28th of every month. "
             "If the 28th falls on a weekend or public holiday, salary will be credited on the preceding business day. "
             "Tax withholding certificates (Form W-2 / local equivalents) will be made available via the Payroll Portal by January 31st annually. "
             "Bank detail changes must be submitted to payroll@abcsolutions.com by the 15th of the month to take effect in that cycle."),
            ("2. Business Expense Reimbursement",
             "Employees will be reimbursed for legitimate business-related expenses. All expense claims must be submitted via the Expense Portal "
             "within 30 days of occurrence. Original receipts are mandatory for all transactions exceeding $25. "
             "Reimbursement claims require manager approval. The finance department conducts random audits, and false claims will trigger disciplinary action."),
            ("3. Travel and Accommodation Policy",
             "Business travel must be pre-approved by the department head. Flights under 6 hours must be booked in Economy Class; "
             "Business Class is allowed only for flights exceeding 6 hours. Hotel accommodation is capped at $150 per night in standard cities "
             "and $250 per night in high-cost cities. Daily meal allowance (per diem) is capped at $50 per day, covering breakfast, lunch, and dinner."),
            ("4. Expense Approval Thresholds",
             "To streamline operations, expense approval authority is divided into thresholds. "
             "Line Managers can approve individual expenses up to $500. Department Directors can approve expenses up to $2,500. "
             "Any expense exceeding $2,500 requires direct written approval from the Chief Financial Officer (CFO) or the Finance Committee.")
        ]
    },
    "Marketing": {
        "title": "ABC Solutions - Marketing & Brand Integrity Guidelines",
        "filename": "marketing_policy.pdf",
        "sections": [
            ("1. Brand Assets and Style System",
             "The ABC Solutions logo and brand assets are intellectual property. The logo must not be stretched, recolored, or modified. "
             "The primary brand color is Slate Blue (Hex: #2563EB) and the secondary brand color is Cool Gray (Hex: #64748B). "
             "All official presentations, templates, and sales brochures must use the approved Google Slides and Doc templates available on the brand portal. "
             "The default corporate font is Inter for all documents and Arial for emails."),
            ("2. Social Media and Public Representation",
             "Only designated spokespersons from the Marketing and PR team are authorized to post on behalf of ABC Solutions. "
             "When posting on personal social media accounts, employees must make it clear that their opinions do not represent ABC Solutions. "
             "Sharing confidential company plans, pre-released products, financial numbers, or photos of internal offices on personal channels is prohibited."),
            ("3. Press Releases and Media Relations",
             "All press releases, blog articles, and external publications must be drafted or approved by the Marketing Team. "
             "Employees contacted by journalists, researchers, or media outlets for comments must forward the inquiry to pr@abcsolutions.com. "
             "No employee is allowed to speak to the media about ABC Solutions without explicit permission and prior briefing by the PR Lead."),
            ("4. Sales Materials and Customer Collateral",
             "All sales decks, proposals, and customer-facing documents must use the latest verified pricing and product spec sheets. "
             "These sheets are updated quarterly by Product Marketing and stored in the Shared Drive. Creating custom pricing matrices "
             "without Finance and Marketing approval is strictly forbidden, as it leads to inconsistent branding and legal risks.")
        ]
    },
    "Operations": {
        "title": "ABC Solutions - Operations & Workplace Manual",
        "filename": "operations_policy.pdf",
        "sections": [
            ("1. Office Entry and Security Badges",
             "ABC Solutions offices are open from 8:00 AM to 8:00 PM on weekdays. Standard working hours are 9:00 AM to 6:00 PM. "
             "All employees must wear their security badges visibly at all times when inside the building. "
             "Visitors must sign in at the reception desk, receive a guest pass, and be accompanied by an ABC Solutions employee at all times. "
             "Losing a security badge must be reported to the facilities manager within 24 hours to disable the card."),
            ("2. Workplace Health and Safety",
             "ABC Solutions is committed to providing a safe working environment. First aid kits are located in the pantry areas on every floor. "
             "In the event of a fire, employees must evacuate via the nearest stairs (do not use elevators) and assemble at the designated "
             "muster point in the main parking lot. Fire drills are conducted semi-annually. Report any safety hazards or broken fixtures to facilities@abcsolutions.com."),
            ("3. Shared Spaces and Meeting Room Bookings",
             "Meeting rooms must be booked in advance using the Microsoft Outlook calendar system. "
             "If a room is unoccupied for more than 15 minutes past the booking start time, the reservation is forfeited. "
             "It is the responsibility of the meeting host to ensure the room is left clean, whiteboard is erased, and AV equipment is turned off. "
             "Eating hot meals inside meeting rooms is prohibited; please use the cafeteria or office pantry."),
            ("4. Mail, Deliveries, and Facility Requests",
             "All official mail and packages are received at the central mailroom on the ground floor. "
             "Employees will receive an email notification when a package arrives. Personal deliveries should be minimized. "
             "Any maintenance requests, including office cleaning, temperature adjustment, desk adjustments, or lighting issues, "
             "must be logged via the Facilities Portal under 'Operations Request'.")
        ]
    }
}

def generate_pdfs():
    print(f"Generating mock data PDFs in: {OUTPUT_DIR}")
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=24,
        leading=28,
        textColor=colors.HexColor('#1E3A8A'),
        spaceAfter=20
    )
    
    h2_style = ParagraphStyle(
        'SecTitle',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2563EB'),
        spaceBefore=15,
        spaceAfter=8
    )
    
    body_style = ParagraphStyle(
        'DocBody',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#374151'),
        spaceAfter=12
    )

    for dept, data in DEPARTMENTS_DATA.items():
        pdf_path = os.path.join(OUTPUT_DIR, data["filename"])
        print(f"Writing {pdf_path}...")
        
        doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=54, leftMargin=54, topMargin=54, bottomMargin=54)
        story = []
        
        # Document Title
        story.append(Paragraph(data["title"], title_style))
        story.append(Spacer(1, 15))
        
        # Document Intro
        intro_text = f"This document outlines the official policies, rules, and guidelines for the {dept} Department of ABC Solutions. " \
                     f"All employees are expected to read, understand, and comply with these regulations. " \
                     f"For any queries regarding these contents, please contact the respective department head."
        story.append(Paragraph(intro_text, body_style))
        story.append(Spacer(1, 10))
        
        # Add sections
        for sec_title, sec_content in data["sections"]:
            story.append(Paragraph(sec_title, h2_style))
            story.append(Paragraph(sec_content, body_style))
            story.append(Spacer(1, 5))
            
        doc.build(story)
        print(f"Finished {data['filename']}")

if __name__ == "__main__":
    generate_pdfs()
