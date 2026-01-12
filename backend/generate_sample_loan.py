"""
Generate a sample loan agreement PDF for testing
"""
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY
from datetime import datetime, timedelta

def create_sample_loan_agreement():
    """Create a comprehensive sample loan agreement PDF"""

    filename = "Sample_Loan_Agreement_TechVentures_2024.pdf"
    doc = SimpleDocTemplate(filename, pagesize=letter,
                            rightMargin=72, leftMargin=72,
                            topMargin=72, bottomMargin=18)

    # Container for the 'Flowable' objects
    elements = []

    # Define styles
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Justify', alignment=TA_JUSTIFY))
    styles.add(ParagraphStyle(name='Center', alignment=TA_CENTER, fontSize=14, spaceAfter=30))

    title_style = styles['Heading1']
    title_style.alignment = TA_CENTER

    heading_style = styles['Heading2']
    body_style = styles['Justify']

    # Title
    title = Paragraph("<b>SENIOR SECURED CREDIT AGREEMENT</b>", title_style)
    elements.append(title)
    elements.append(Spacer(1, 12))

    subtitle = Paragraph("between", styles['Center'])
    elements.append(subtitle)

    borrower = Paragraph("<b>TECHVENTURES INDUSTRIES LIMITED</b><br/>(as Borrower)", styles['Center'])
    elements.append(borrower)
    elements.append(Spacer(1, 12))

    lender = Paragraph("<b>EUROPEAN COMMERCIAL BANK PLC</b><br/>(as Lender)", styles['Center'])
    elements.append(lender)
    elements.append(Spacer(1, 24))

    date_text = Paragraph(f"Dated: {datetime.now().strftime('%B %d, %Y')}", styles['Center'])
    elements.append(date_text)
    elements.append(Spacer(1, 12))

    amount = Paragraph("<b>€15,000,000 Term Loan Facility</b>", styles['Center'])
    elements.append(amount)

    elements.append(PageBreak())

    # Agreement Details
    elements.append(Paragraph("<b>1. PARTIES AND FACILITY</b>", heading_style))
    elements.append(Spacer(1, 12))

    party_text = """This SENIOR SECURED CREDIT AGREEMENT (this "Agreement") is entered into as of January 12, 2024,
    between TECHVENTURES INDUSTRIES LIMITED, a company incorporated under the laws of Ireland with registered
    number IE123456 (the "Borrower"), and EUROPEAN COMMERCIAL BANK PLC, a banking corporation organized under
    the laws of the United Kingdom (the "Lender")."""
    elements.append(Paragraph(party_text, body_style))
    elements.append(Spacer(1, 12))

    facility_text = """The Lender agrees to provide to the Borrower a term loan facility in the aggregate principal
    amount of FIFTEEN MILLION EUROS (€15,000,000) (the "Facility"). The Facility shall have a maturity date of
    January 12, 2029 (the "Maturity Date"), being five years from the date of this Agreement."""
    elements.append(Paragraph(facility_text, body_style))
    elements.append(Spacer(1, 12))

    interest_text = """Interest on the Facility shall accrue at a rate of EURIBOR plus 3.75% per annum,
    payable quarterly in arrears on March 31, June 30, September 30, and December 31 of each year."""
    elements.append(Paragraph(interest_text, body_style))
    elements.append(Spacer(1, 24))

    # Financial Covenants Section
    elements.append(Paragraph("<b>2. FINANCIAL COVENANTS</b>", heading_style))
    elements.append(Spacer(1, 12))

    intro_covenant = """The Borrower covenants and agrees that, from the date hereof until payment in full of all
    obligations under this Agreement, it shall maintain compliance with the following financial covenants,
    to be tested quarterly based on the Borrower's consolidated financial statements:"""
    elements.append(Paragraph(intro_covenant, body_style))
    elements.append(Spacer(1, 12))

    # Leverage Covenant
    elements.append(Paragraph("<b>2.1 Maximum Leverage Ratio</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    leverage_text = """The Borrower shall maintain at all times a ratio of Total Debt to EBITDA (the "Leverage Ratio")
    not exceeding 3.5:1.0, calculated on a rolling four-quarter basis. For purposes of this covenant, "Total Debt"
    means all indebtedness for borrowed money, including this Facility, and "EBITDA" means earnings before interest,
    taxes, depreciation, and amortization, as calculated in accordance with IFRS."""
    elements.append(Paragraph(leverage_text, body_style))
    elements.append(Spacer(1, 12))

    # Interest Coverage Covenant
    elements.append(Paragraph("<b>2.2 Minimum Interest Coverage Ratio</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    coverage_text = """The Borrower shall maintain at all times a ratio of EBITDA to Interest Expense
    (the "Interest Coverage Ratio") of not less than 4.0:1.0, calculated on a rolling four-quarter basis.
    "Interest Expense" means all interest, fees, and charges paid or payable in respect of borrowed money."""
    elements.append(Paragraph(coverage_text, body_style))
    elements.append(Spacer(1, 12))

    # Minimum Liquidity Covenant
    elements.append(Paragraph("<b>2.3 Minimum Liquidity</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    liquidity_text = """The Borrower shall maintain at all times minimum unrestricted cash and cash equivalents
    of not less than €2,000,000. Such liquidity shall be maintained in accounts with the Lender or its affiliates."""
    elements.append(Paragraph(liquidity_text, body_style))
    elements.append(Spacer(1, 12))

    # Debt Service Coverage
    elements.append(Paragraph("<b>2.4 Minimum Debt Service Coverage Ratio</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    dscr_text = """The Borrower shall maintain a ratio of Cash Flow Available for Debt Service to Total Debt Service
    of not less than 1.25:1.0. "Cash Flow Available for Debt Service" means EBITDA less capital expenditures,
    taxes paid, and dividends paid. "Total Debt Service" means all principal and interest payments on funded debt."""
    elements.append(Paragraph(dscr_text, body_style))
    elements.append(Spacer(1, 24))

    # ESG Covenants
    elements.append(Paragraph("<b>3. ENVIRONMENTAL, SOCIAL AND GOVERNANCE COVENANTS</b>", heading_style))
    elements.append(Spacer(1, 12))

    esg_intro = """In recognition of the importance of sustainable business practices, the Borrower agrees to
    comply with the following ESG-related covenants:"""
    elements.append(Paragraph(esg_intro, body_style))
    elements.append(Spacer(1, 12))

    # Carbon Emissions
    elements.append(Paragraph("<b>3.1 Carbon Emissions Reduction</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    carbon_text = """The Borrower shall reduce its total Scope 1 and Scope 2 greenhouse gas emissions by at least
    5% year-over-year, measured in metric tons of CO2 equivalent. The Borrower shall provide an annual emissions
    report verified by an independent third party, to be delivered within 90 days of each fiscal year end."""
    elements.append(Paragraph(carbon_text, body_style))
    elements.append(Spacer(1, 12))

    # Renewable Energy
    elements.append(Paragraph("<b>3.2 Renewable Energy Usage</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    renewable_text = """The Borrower shall maintain a minimum of 40% of its total energy consumption from
    renewable sources. This shall be measured annually and reported with supporting documentation from energy
    suppliers."""
    elements.append(Paragraph(renewable_text, body_style))
    elements.append(Spacer(1, 12))

    # Gender Diversity
    elements.append(Paragraph("<b>3.3 Board Gender Diversity</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    diversity_text = """The Borrower shall maintain at least 30% representation of women on its Board of Directors.
    This covenant shall be tested annually as of December 31 of each year."""
    elements.append(Paragraph(diversity_text, body_style))
    elements.append(Spacer(1, 24))

    # Operational Covenants
    elements.append(Paragraph("<b>4. OPERATIONAL COVENANTS</b>", heading_style))
    elements.append(Spacer(1, 12))

    # CapEx Limit
    elements.append(Paragraph("<b>4.1 Capital Expenditure Limitation</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    capex_text = """The Borrower shall not incur capital expenditures in excess of €5,000,000 in any fiscal year
    without the prior written consent of the Lender."""
    elements.append(Paragraph(capex_text, body_style))
    elements.append(Spacer(1, 12))

    # Dividend Restriction
    elements.append(Paragraph("<b>4.2 Dividend and Distribution Restrictions</b>", styles['Heading3']))
    elements.append(Spacer(1, 6))
    dividend_text = """The Borrower shall not declare or pay any dividends or make any distributions to its
    shareholders if (a) a Default or Event of Default has occurred and is continuing, or (b) such payment would
    cause the Leverage Ratio to exceed 3.0:1.0."""
    elements.append(Paragraph(dividend_text, body_style))
    elements.append(Spacer(1, 24))

    # Reporting Requirements
    elements.append(Paragraph("<b>5. REPORTING REQUIREMENTS</b>", heading_style))
    elements.append(Spacer(1, 12))

    reporting_text = """The Borrower shall deliver to the Lender: (a) audited annual financial statements within
    120 days of fiscal year end; (b) unaudited quarterly financial statements within 45 days of each quarter end;
    (c) a Compliance Certificate certifying compliance with all covenants within 10 days of each financial statement
    delivery; and (d) annual ESG reports within 90 days of fiscal year end."""
    elements.append(Paragraph(reporting_text, body_style))
    elements.append(Spacer(1, 24))

    # Events of Default
    elements.append(Paragraph("<b>6. EVENTS OF DEFAULT</b>", heading_style))
    elements.append(Spacer(1, 12))

    default_text = """An Event of Default shall occur if: (a) the Borrower fails to make any payment when due;
    (b) the Borrower breaches any covenant and fails to cure within 30 days; (c) any representation or warranty
    proves to be incorrect in any material respect; or (d) the Borrower becomes insolvent or bankrupt."""
    elements.append(Paragraph(default_text, body_style))
    elements.append(Spacer(1, 24))

    # Signatures
    elements.append(Paragraph("<b>IN WITNESS WHEREOF</b>, the parties have executed this Agreement as of the date first above written.", body_style))
    elements.append(Spacer(1, 48))

    sig_borrower = """<b>TECHVENTURES INDUSTRIES LIMITED</b><br/><br/>
    By: _________________________________<br/>
    Name: Sarah O'Connor<br/>
    Title: Chief Financial Officer<br/>
    Date: {0}""".format(datetime.now().strftime('%B %d, %Y'))
    elements.append(Paragraph(sig_borrower, body_style))
    elements.append(Spacer(1, 36))

    sig_lender = """<b>EUROPEAN COMMERCIAL BANK PLC</b><br/><br/>
    By: _________________________________<br/>
    Name: James Mitchell<br/>
    Title: Managing Director, Corporate Lending<br/>
    Date: {0}""".format(datetime.now().strftime('%B %d, %Y'))
    elements.append(Paragraph(sig_lender, body_style))

    # Build PDF
    doc.build(elements)
    print(f"✅ Generated: {filename}")
    print(f"📍 Location: /Users/subomi/Desktop/Hack26/covenant-compass/{filename}")
    print("\nLoan Details:")
    print("  Borrower: TechVentures Industries Limited")
    print("  Lender: European Commercial Bank PLC")
    print("  Amount: €15,000,000")
    print("  Maturity: January 12, 2029")
    print("\nCovenants included:")
    print("  Financial:")
    print("    - Maximum Leverage Ratio (Debt/EBITDA ≤ 3.5)")
    print("    - Minimum Interest Coverage (EBITDA/Interest ≥ 4.0)")
    print("    - Minimum Liquidity (≥ €2,000,000)")
    print("    - Minimum Debt Service Coverage (≥ 1.25)")
    print("  ESG:")
    print("    - Carbon Emissions Reduction (5% YoY)")
    print("    - Renewable Energy Usage (≥ 40%)")
    print("    - Board Gender Diversity (≥ 30%)")
    print("  Operational:")
    print("    - Capital Expenditure Limit (≤ €5,000,000/year)")
    print("    - Dividend Restrictions")

if __name__ == "__main__":
    create_sample_loan_agreement()
