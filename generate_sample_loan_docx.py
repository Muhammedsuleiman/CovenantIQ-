"""
Generate a sample loan agreement as a Word document for testing
"""
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from datetime import datetime

def create_sample_loan_agreement():
    """Create a comprehensive sample loan agreement Word document"""

    doc = Document()

    # Set normal style
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)

    # Title
    title = doc.add_heading('SENIOR SECURED CREDIT AGREEMENT', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER

    # Parties
    parties = doc.add_paragraph('between', style='Heading 2')
    parties.alignment = WD_ALIGN_PARAGRAPH.CENTER

    borrower = doc.add_paragraph('TECHVENTURES INDUSTRIES LIMITED')
    borrower.alignment = WD_ALIGN_PARAGRAPH.CENTER
    borrower.runs[0].bold = True

    borrower_sub = doc.add_paragraph('(as Borrower)')
    borrower_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()  # Spacer

    lender = doc.add_paragraph('EUROPEAN COMMERCIAL BANK PLC')
    lender.alignment = WD_ALIGN_PARAGRAPH.CENTER
    lender.runs[0].bold = True

    lender_sub = doc.add_paragraph('(as Lender)')
    lender_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    doc.add_paragraph()  # Spacer

    date_para = doc.add_paragraph(f'Dated: {datetime.now().strftime("%B %d, %Y")}')
    date_para.alignment = WD_ALIGN_PARAGRAPH.CENTER

    amount_para = doc.add_paragraph('€15,000,000 Term Loan Facility')
    amount_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    amount_para.runs[0].bold = True

    doc.add_page_break()

    # 1. PARTIES AND FACILITY
    doc.add_heading('1. PARTIES AND FACILITY', level=1)

    doc.add_paragraph(
        'This SENIOR SECURED CREDIT AGREEMENT (this "Agreement") is entered into as of January 12, 2024, '
        'between TECHVENTURES INDUSTRIES LIMITED, a company incorporated under the laws of Ireland with '
        'registered number IE123456 (the "Borrower"), and EUROPEAN COMMERCIAL BANK PLC, a banking corporation '
        'organized under the laws of the United Kingdom (the "Lender").'
    )

    doc.add_paragraph(
        'The Lender agrees to provide to the Borrower a term loan facility in the aggregate principal amount '
        'of FIFTEEN MILLION EUROS (€15,000,000) (the "Facility"). The Facility shall have a maturity date of '
        'January 12, 2029 (the "Maturity Date"), being five years from the date of this Agreement.'
    )

    doc.add_paragraph(
        'Interest on the Facility shall accrue at a rate of EURIBOR plus 3.75% per annum, payable quarterly '
        'in arrears on March 31, June 30, September 30, and December 31 of each year.'
    )

    # 2. FINANCIAL COVENANTS
    doc.add_heading('2. FINANCIAL COVENANTS', level=1)

    doc.add_paragraph(
        'The Borrower covenants and agrees that, from the date hereof until payment in full of all obligations '
        'under this Agreement, it shall maintain compliance with the following financial covenants, to be tested '
        'quarterly based on the Borrower\'s consolidated financial statements:'
    )

    # 2.1 Leverage Ratio
    doc.add_heading('2.1 Maximum Leverage Ratio', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain at all times a ratio of Total Debt to EBITDA (the "Leverage Ratio") not '
        'exceeding 3.5:1.0, calculated on a rolling four-quarter basis. For purposes of this covenant, "Total Debt" '
        'means all indebtedness for borrowed money, including this Facility, and "EBITDA" means earnings before '
        'interest, taxes, depreciation, and amortization, as calculated in accordance with IFRS.'
    )

    # 2.2 Interest Coverage
    doc.add_heading('2.2 Minimum Interest Coverage Ratio', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain at all times a ratio of EBITDA to Interest Expense (the "Interest Coverage '
        'Ratio") of not less than 4.0:1.0, calculated on a rolling four-quarter basis. "Interest Expense" means '
        'all interest, fees, and charges paid or payable in respect of borrowed money.'
    )

    # 2.3 Minimum Liquidity
    doc.add_heading('2.3 Minimum Liquidity', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain at all times minimum unrestricted cash and cash equivalents of not less '
        'than €2,000,000. Such liquidity shall be maintained in accounts with the Lender or its affiliates.'
    )

    # 2.4 Debt Service Coverage
    doc.add_heading('2.4 Minimum Debt Service Coverage Ratio', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain a ratio of Cash Flow Available for Debt Service to Total Debt Service of '
        'not less than 1.25:1.0. "Cash Flow Available for Debt Service" means EBITDA less capital expenditures, '
        'taxes paid, and dividends paid. "Total Debt Service" means all principal and interest payments on funded debt.'
    )

    # 3. ESG COVENANTS
    doc.add_heading('3. ENVIRONMENTAL, SOCIAL AND GOVERNANCE COVENANTS', level=1)

    doc.add_paragraph(
        'In recognition of the importance of sustainable business practices, the Borrower agrees to comply with '
        'the following ESG-related covenants:'
    )

    # 3.1 Carbon Emissions
    doc.add_heading('3.1 Carbon Emissions Reduction', level=2)
    doc.add_paragraph(
        'The Borrower shall reduce its total Scope 1 and Scope 2 greenhouse gas emissions by at least 5% '
        'year-over-year, measured in metric tons of CO2 equivalent. The Borrower shall provide an annual emissions '
        'report verified by an independent third party, to be delivered within 90 days of each fiscal year end.'
    )

    # 3.2 Renewable Energy
    doc.add_heading('3.2 Renewable Energy Usage', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain a minimum of 40% of its total energy consumption from renewable sources. '
        'This shall be measured annually and reported with supporting documentation from energy suppliers.'
    )

    # 3.3 Gender Diversity
    doc.add_heading('3.3 Board Gender Diversity', level=2)
    doc.add_paragraph(
        'The Borrower shall maintain at least 30% representation of women on its Board of Directors. This '
        'covenant shall be tested annually as of December 31 of each year.'
    )

    # 4. OPERATIONAL COVENANTS
    doc.add_heading('4. OPERATIONAL COVENANTS', level=1)

    # 4.1 CapEx
    doc.add_heading('4.1 Capital Expenditure Limitation', level=2)
    doc.add_paragraph(
        'The Borrower shall not incur capital expenditures in excess of €5,000,000 in any fiscal year without '
        'the prior written consent of the Lender.'
    )

    # 4.2 Dividends
    doc.add_heading('4.2 Dividend and Distribution Restrictions', level=2)
    doc.add_paragraph(
        'The Borrower shall not declare or pay any dividends or make any distributions to its shareholders if '
        '(a) a Default or Event of Default has occurred and is continuing, or (b) such payment would cause the '
        'Leverage Ratio to exceed 3.0:1.0.'
    )

    # 5. REPORTING
    doc.add_heading('5. REPORTING REQUIREMENTS', level=1)
    doc.add_paragraph(
        'The Borrower shall deliver to the Lender: (a) audited annual financial statements within 120 days of '
        'fiscal year end; (b) unaudited quarterly financial statements within 45 days of each quarter end; '
        '(c) a Compliance Certificate certifying compliance with all covenants within 10 days of each financial '
        'statement delivery; and (d) annual ESG reports within 90 days of fiscal year end.'
    )

    # 6. EVENTS OF DEFAULT
    doc.add_heading('6. EVENTS OF DEFAULT', level=1)
    doc.add_paragraph(
        'An Event of Default shall occur if: (a) the Borrower fails to make any payment when due; (b) the '
        'Borrower breaches any covenant and fails to cure within 30 days; (c) any representation or warranty '
        'proves to be incorrect in any material respect; or (d) the Borrower becomes insolvent or bankrupt.'
    )

    # Signatures
    doc.add_paragraph()
    doc.add_paragraph()
    witness = doc.add_paragraph('IN WITNESS WHEREOF, the parties have executed this Agreement as of the date first above written.')
    witness.runs[0].bold = True

    doc.add_paragraph()
    doc.add_paragraph()
    doc.add_paragraph()

    doc.add_paragraph('TECHVENTURES INDUSTRIES LIMITED').runs[0].bold = True
    doc.add_paragraph()
    doc.add_paragraph('By: _________________________________')
    doc.add_paragraph('Name: Sarah O\'Connor')
    doc.add_paragraph('Title: Chief Financial Officer')
    doc.add_paragraph(f'Date: {datetime.now().strftime("%B %d, %Y")}')

    doc.add_paragraph()
    doc.add_paragraph()

    doc.add_paragraph('EUROPEAN COMMERCIAL BANK PLC').runs[0].bold = True
    doc.add_paragraph()
    doc.add_paragraph('By: _________________________________')
    doc.add_paragraph('Name: James Mitchell')
    doc.add_paragraph('Title: Managing Director, Corporate Lending')
    doc.add_paragraph(f'Date: {datetime.now().strftime("%B %d, %Y")}')

    # Save the document
    filename = 'Sample_Loan_Agreement_TechVentures_2024.docx'
    doc.save(filename)

    print(f'✅ Generated: {filename}')
    print(f'📍 Location: /Users/subomi/Desktop/Hack26/covenant-compass/{filename}')
    print()
    print('Loan Details:')
    print('  Borrower: TechVentures Industries Limited')
    print('  Lender: European Commercial Bank PLC')
    print('  Amount: €15,000,000')
    print('  Maturity: January 12, 2029')
    print()
    print('Covenants included:')
    print('  Financial (4):')
    print('    - Maximum Leverage Ratio (Debt/EBITDA ≤ 3.5)')
    print('    - Minimum Interest Coverage (EBITDA/Interest ≥ 4.0)')
    print('    - Minimum Liquidity (≥ €2,000,000)')
    print('    - Minimum Debt Service Coverage (≥ 1.25)')
    print('  ESG (3):')
    print('    - Carbon Emissions Reduction (5% YoY)')
    print('    - Renewable Energy Usage (≥ 40%)')
    print('    - Board Gender Diversity (≥ 30%)')
    print('  Operational (2):')
    print('    - Capital Expenditure Limit (≤ €5,000,000/year)')
    print('    - Dividend Restrictions')
    print()
    print('📤 You can now upload this document to test the AI extraction!')

if __name__ == '__main__':
    create_sample_loan_agreement()
