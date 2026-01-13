import anthropic
from app.config import settings
import json
import logging
import re

logger = logging.getLogger(__name__)

class ClaudeService:
    """
    Anthropic Claude API integration for extracting covenant data from loan agreements.
    Uses Claude 3.5 Sonnet for comprehensive LMA document analysis.
    """
    
    def __init__(self):
        self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)
    
    async def extract_covenants_from_agreement(self, pdf_text: str, loan_title: str) -> dict:
        """
        Extract covenant data from loan agreement using Claude API.
        
        Args:
            pdf_text: Extracted text from PDF loan agreement
            loan_title: Title of the loan agreement
            
        Returns:
            Structured dictionary with extracted data
        """
        
        system_prompt = """You are a financial document analysis expert specializing in LMA (Loan Market Association) loan agreements.
Your task is to extract covenant information from European syndicated loan agreements with precision.

Focus on:
- Financial covenants (DSCR, leverage ratios, interest coverage, etc.)
- ESG/Sustainability-linked covenants (carbon emissions, renewable energy %, DEI metrics, water usage, waste reduction, etc.)
- Operational covenants
- Information covenants"""

        user_prompt = f"""Analyze this loan agreement titled "{loan_title}" and extract ALL covenants.

CRITICAL: Pay special attention to ESG/Sustainability-linked covenants including:
- Carbon emissions reduction targets
- Renewable energy capacity percentages
- Diversity & Inclusion (DEI) metrics (e.g., board diversity, gender pay gap)
- Water usage efficiency
- Waste recycling rates
- Biodiversity protection measures
- Social impact KPIs

For EACH covenant found, provide:
1. covenant_name: Descriptive name (e.g., "Debt Service Coverage Ratio", "Carbon Emissions Reduction")
2. covenant_type: One of ["financial", "operational", "information", "esg"]
3. description: Detailed explanation of the covenant requirement
4. threshold_value: Numeric threshold if applicable (null if none)
5. threshold_operator: One of [">", "<", ">=", "<=", "="] or null
6. measurement_frequency: One of ["monthly", "quarterly", "annually", "on-demand"] or null
7. current_value: If a recent/current measurement value is mentioned in the document, extract it (null if not mentioned)
8. esg_category: For ESG covenants, categorize as one of:
   - "carbon_emissions" (for CO2/GHG reduction targets)
   - "renewable_energy" (for clean energy % or capacity)
   - "dei_metrics" (for diversity, equity, inclusion)
   - "water_usage" (for water efficiency targets)
   - "waste_reduction" (for recycling/waste management)
   - "biodiversity" (for nature protection)
   - "social_impact" (for community/social KPIs)
   - "other" (for other ESG metrics)
   - null (for non-ESG covenants)

ALSO extract these loan-level fields:
- borrower_name: Name of the borrowing company/entity
- lender: Name of the lending institution
- loan_amount: Principal loan amount as a number (e.g., 15000000 for €15M)
- currency: Currency code (e.g., "EUR", "USD", "GBP")
- origination_date: Loan start date in ISO format (YYYY-MM-DD)
- maturity_date: Loan end/maturity date in ISO format (YYYY-MM-DD)
- interest_rate: Base interest rate (as decimal, e.g., 0.0525 for 5.25%)
- purpose: Purpose of the loan

IF the document contains borrower financial statements or historical financial data, extract them as well:
- reporting_period: The date/period the financial data represents (YYYY-MM-DD format, use end of quarter/year)
- revenue: Total revenue/turnover
- ebitda: EBITDA (Earnings Before Interest, Taxes, Depreciation, and Amortization)
- total_debt: Total debt or borrowings
- total_assets: Total assets
- total_equity: Total equity or shareholders' equity
- cash_and_equivalents: Cash and cash equivalents
- interest_expense: Interest expense for the period
- capex: Capital expenditures
- free_cash_flow: Free cash flow

Extract ALL historical periods mentioned (e.g., FY2023, Q4 2023, FY2022, etc.)

Return ONLY valid JSON in this exact format:
{{
  "borrower_name": "string or null",
  "lender": "string or null",
  "loan_amount": number or null,
  "currency": "string or null",
  "origination_date": "YYYY-MM-DD or null",
  "maturity_date": "YYYY-MM-DD or null",
  "interest_rate": number or null,
  "purpose": "string or null",
  "covenants": [
    {{
      "covenant_name": "string",
      "covenant_type": "financial|operational|information|esg",
      "description": "string",
      "threshold_value": number or null,
      "threshold_operator": "string or null",
      "measurement_frequency": "string or null",
      "esg_category": "string or null",
      "current_value": number or null
    }}
  ],
  "financials": [
    {{
      "reporting_period": "YYYY-MM-DD",
      "revenue": number or null,
      "ebitda": number or null,
      "total_debt": number or null,
      "total_assets": number or null,
      "total_equity": number or null,
      "cash_and_equivalents": number or null,
      "interest_expense": number or null,
      "capex": number or null,
      "free_cash_flow": number or null
    }}
  ]
}}

Document text:
{pdf_text[:50000]}"""  # Limit to 50k chars for API limits

        try:
            logger.info(f"Calling Claude API for covenant extraction from '{loan_title}'")
            
            message = self.client.messages.create(
                model=settings.ANTHROPIC_MODEL,
                max_tokens=4096,
                temperature=0.1,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_prompt}
                ]
            )
            
            response_text = message.content[0].text
            logger.info(f"Received response from Claude API (length: {len(response_text)} chars)")
            
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find raw JSON
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    json_str = response_text
            
            # Parse JSON
            result = json.loads(json_str)
            logger.info(f"Successfully extracted {len(result.get('covenants', []))} covenants")
            logger.info(f"Loan info extracted - Borrower: {result.get('borrower_name')}, Amount: {result.get('loan_amount')}, Currency: {result.get('currency')}")
            logger.info(f"Dates - Origination: {result.get('origination_date')}, Maturity: {result.get('maturity_date')}")

            return result
            
        except anthropic.APIError as e:
            logger.error(f"Claude API error: {str(e)}")
            raise Exception(f"AI extraction failed: {str(e)}")
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse Claude response as JSON: {str(e)}")
            logger.error(f"Response was: {response_text[:500]}")
            raise Exception("Failed to parse AI response")
        except Exception as e:
            logger.error(f"Unexpected error in Claude extraction: {str(e)}")
            raise

# Singleton instance
claude_service = ClaudeService()
