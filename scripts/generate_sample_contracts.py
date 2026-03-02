"""Generate synthetic sample contracts for testing.

Usage: python -m scripts.generate_sample_contracts
Output: data/sample/*.docx
"""

from datetime import date
from pathlib import Path

from docx import Document
from docx.shared import Pt

SAMPLE_DIR = Path(__file__).resolve().parent.parent / "data" / "sample"

CONTRACTS = [
    # ── 2023 contracts (early portfolio, weaker terms) ──────────────────
    {
        "counterparty": "CyberShield Dynamics",
        "address": "123 Threat Lane, San Francisco, CA 94105",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2023, 7, 1),
        "expiration_date": date(2024, 6, 30),
        "contract_value": 180_000,
        "liability_cap": "$360,000 (two times the annual subscription fees)",
        "liability_cap_carveout": "This limitation shall not apply to breaches of confidentiality obligations or intellectual property indemnification.",
        "indemnity": "mutual",
        "payment_terms": 45,
        "warranty_months": 6,
        "termination_notice_days": 60,
        "termination_for_convenience": True,
        "sla_uptime": "99.5%",
        "sla_credits": "5% of monthly fees for each 0.1% below target",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "NetWatch Security",
        "address": "456 Packet Drive, Austin, TX 78701",
        "contract_type": "Master Services Agreement",
        "effective_date": date(2023, 8, 15),
        "expiration_date": date(2025, 8, 14),
        "contract_value": 420_000,
        "liability_cap": "$1,260,000 (three times the total contract value)",
        "liability_cap_carveout": "The foregoing limitation shall not apply to (i) indemnification obligations for IP infringement, (ii) breaches of confidentiality, or (iii) willful misconduct.",
        "indemnity": "mutual",
        "payment_terms": 45,
        "warranty_months": 6,
        "termination_notice_days": 60,
        "termination_for_convenience": True,
        "sla_uptime": "99.5%",
        "sla_credits": "5% of monthly fees",
        "auto_renewal": False,
        "renewal_term_months": 0,
    },
    {
        "counterparty": "DataVault Analytics",
        "address": "789 Query Blvd, Seattle, WA 98101",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2023, 10, 1),
        "expiration_date": date(2024, 9, 30),
        "contract_value": 360_000,
        "liability_cap": "$720,000 (two times the annual subscription fees)",
        "liability_cap_carveout": "This limitation does not apply to data breach liability or IP indemnification obligations.",
        "indemnity": "mutual",
        "payment_terms": 60,
        "warranty_months": 3,
        "termination_notice_days": 90,
        "termination_for_convenience": True,
        "sla_uptime": "99.0%",
        "sla_credits": "10% of monthly fees",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "SentinelOps Inc",
        "address": "888 Alert Plaza, Washington, DC 20001",
        "contract_type": "Software License Agreement",
        "effective_date": date(2023, 11, 1),
        "expiration_date": date(2024, 10, 31),
        "contract_value": 150_000,
        "liability_cap": "$150,000 (equal to the total license fees paid under this Agreement)",
        "liability_cap_carveout": "Excluding liability for IP indemnification.",
        "indemnity": "one-way (Licensor indemnifies Licensee)",
        "payment_terms": 60,
        "warranty_months": 3,
        "termination_notice_days": 90,
        "termination_for_convenience": False,
        "sla_uptime": None,
        "sla_credits": None,
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "CloudMatrix Solutions",
        "address": "321 Nimbus Ave, Denver, CO 80202",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2023, 12, 1),
        "expiration_date": date(2024, 11, 30),
        "contract_value": 96_000,
        "liability_cap": "$96,000 (equal to the annual contract value)",
        "liability_cap_carveout": "No carve-outs to the limitation of liability.",
        "indemnity": "one-way (Provider indemnifies Customer for IP claims)",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.0%",
        "sla_credits": "5% of monthly fees",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    # ── 2024 contracts (mid portfolio, mixed terms) ─────────────────────
    {
        "counterparty": "ZeroTrust Systems",
        "address": "555 Identity Way, Boston, MA 02110",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2024, 1, 1),
        "expiration_date": date(2025, 12, 31),
        "contract_value": 240_000,
        "liability_cap": "$480,000 (two times the annual subscription fees)",
        "liability_cap_carveout": "This limitation shall not apply to IP infringement indemnification or willful misconduct.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.9%",
        "sla_credits": "10% of monthly fees per 0.1% shortfall",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "ComplianceAI Corp",
        "address": "200 Audit Circle, Chicago, IL 60601",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2024, 3, 1),
        "expiration_date": date(2025, 2, 28),
        "contract_value": 144_000,
        "liability_cap": "$288,000 (two times the annual subscription fees)",
        "liability_cap_carveout": "Excluding data breach notification costs, regulatory fines arising from Provider's negligence, and IP indemnification.",
        "indemnity": "mutual",
        "payment_terms": 45,
        "warranty_months": 6,
        "termination_notice_days": 60,
        "termination_for_convenience": True,
        "sla_uptime": "99.5%",
        "sla_credits": "10% of monthly fees",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "CyberShield Dynamics",
        "address": "123 Threat Lane, San Francisco, CA 94105",
        "contract_type": "Master Services Agreement",
        "effective_date": date(2024, 4, 1),
        "expiration_date": date(2026, 3, 31),
        "contract_value": 600_000,
        "liability_cap": "$1,200,000 (two times the total contract value)",
        "liability_cap_carveout": "The foregoing limitation shall not apply to (i) indemnification obligations for IP infringement, (ii) breaches of confidentiality, or (iii) willful misconduct.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.9%",
        "sla_credits": "10% of monthly fees",
        "auto_renewal": False,
        "renewal_term_months": 0,
    },
    {
        "counterparty": "StackArmor Technologies",
        "address": "100 Pipeline St, Portland, OR 97201",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2024, 5, 1),
        "expiration_date": date(2025, 4, 30),
        "contract_value": 72_000,
        "liability_cap": "$72,000 (equal to the annual subscription fees)",
        "liability_cap_carveout": "No carve-outs.",
        "indemnity": "one-way (Provider indemnifies Customer for IP claims)",
        "payment_terms": 15,
        "warranty_months": 24,
        "termination_notice_days": 15,
        "termination_for_convenience": True,
        "sla_uptime": "99.99%",
        "sla_credits": "20% of monthly fees per 0.01% shortfall",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "NetWatch Security",
        "address": "456 Packet Drive, Austin, TX 78701",
        "contract_type": "Software License Agreement",
        "effective_date": date(2024, 6, 1),
        "expiration_date": date(2025, 5, 31),
        "contract_value": 200_000,
        "liability_cap": "$400,000 (two times annual license fees)",
        "liability_cap_carveout": "Excluding IP indemnification and data breach liability.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 6,
        "termination_notice_days": 60,
        "termination_for_convenience": False,
        "sla_uptime": None,
        "sla_credits": None,
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "DataVault Analytics",
        "address": "789 Query Blvd, Seattle, WA 98101",
        "contract_type": "Master Services Agreement",
        "effective_date": date(2024, 8, 1),
        "expiration_date": date(2026, 7, 31),
        "contract_value": 800_000,
        "liability_cap": "$2,400,000 (three times the total contract value)",
        "liability_cap_carveout": "Excluding confidentiality breaches, data breaches, and IP indemnification.",
        "indemnity": "mutual",
        "payment_terms": 60,
        "warranty_months": 6,
        "termination_notice_days": 90,
        "termination_for_convenience": True,
        "sla_uptime": "99.5%",
        "sla_credits": "5% of monthly fees",
        "auto_renewal": False,
        "renewal_term_months": 0,
    },
    {
        "counterparty": "SentinelOps Inc",
        "address": "888 Alert Plaza, Washington, DC 20001",
        "contract_type": "Data Processing Agreement",
        "effective_date": date(2024, 10, 1),
        "expiration_date": date(2025, 9, 30),
        "contract_value": 120_000,
        "liability_cap": "$500,000",
        "liability_cap_carveout": "Excluding data breach notification costs, regulatory fines arising from Processor's negligence, and IP indemnification.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 90,
        "termination_for_convenience": False,
        "sla_uptime": "99.9%",
        "sla_credits": "10% of monthly fees",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "CloudMatrix Solutions",
        "address": "321 Nimbus Ave, Denver, CO 80202",
        "contract_type": "Professional Services Statement of Work",
        "effective_date": date(2024, 11, 15),
        "expiration_date": date(2025, 5, 14),
        "contract_value": 85_000,
        "liability_cap": "$170,000 (two times the total fees under this SOW)",
        "liability_cap_carveout": "No carve-outs.",
        "indemnity": "one-way (Provider indemnifies Client)",
        "payment_terms": 30,
        "warranty_months": 1,
        "termination_notice_days": 15,
        "termination_for_convenience": True,
        "sla_uptime": None,
        "sla_credits": None,
        "auto_renewal": False,
        "renewal_term_months": 0,
    },
    # ── 2025 contracts (stronger negotiated terms) ──────────────────────
    {
        "counterparty": "ZeroTrust Systems",
        "address": "555 Identity Way, Boston, MA 02110",
        "contract_type": "Master Services Agreement",
        "effective_date": date(2025, 1, 1),
        "expiration_date": date(2027, 12, 31),
        "contract_value": 480_000,
        "liability_cap": "$960,000 (two times the total contract value)",
        "liability_cap_carveout": "This limitation shall not apply to IP infringement indemnification, confidentiality breaches, or willful misconduct.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.9%",
        "sla_credits": "10% of monthly fees per 0.1% shortfall",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "ComplianceAI Corp",
        "address": "200 Audit Circle, Chicago, IL 60601",
        "contract_type": "Data Processing Agreement",
        "effective_date": date(2025, 4, 1),
        "expiration_date": date(2026, 3, 31),
        "contract_value": 48_000,
        "liability_cap": "$200,000",
        "liability_cap_carveout": "Excluding data breach notification costs and regulatory fines arising from Processor's negligence.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 60,
        "termination_for_convenience": False,
        "sla_uptime": None,
        "sla_credits": None,
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "StackArmor Technologies",
        "address": "100 Pipeline St, Portland, OR 97201",
        "contract_type": "Software License Agreement",
        "effective_date": date(2025, 7, 1),
        "expiration_date": date(2026, 6, 30),
        "contract_value": 160_000,
        "liability_cap": "$320,000 (two times annual license fees)",
        "liability_cap_carveout": "Excluding IP indemnification.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.9%",
        "sla_credits": "15% of monthly fees",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
    {
        "counterparty": "CyberShield Dynamics",
        "address": "123 Threat Lane, San Francisco, CA 94105",
        "contract_type": "Professional Services Statement of Work",
        "effective_date": date(2025, 10, 1),
        "expiration_date": date(2026, 3, 31),
        "contract_value": 250_000,
        "liability_cap": "$500,000 (two times the total fees under this SOW)",
        "liability_cap_carveout": "Excluding IP indemnification.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 3,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": None,
        "sla_credits": None,
        "auto_renewal": False,
        "renewal_term_months": 0,
    },
    # ── 2026 contract (latest, best terms) ──────────────────────────────
    {
        "counterparty": "NetWatch Security",
        "address": "456 Packet Drive, Austin, TX 78701",
        "contract_type": "SaaS Subscription Agreement",
        "effective_date": date(2026, 1, 1),
        "expiration_date": date(2027, 12, 31),
        "contract_value": 300_000,
        "liability_cap": "$600,000 (two times the annual subscription fees)",
        "liability_cap_carveout": "This limitation shall not apply to IP infringement indemnification or willful misconduct.",
        "indemnity": "mutual",
        "payment_terms": 30,
        "warranty_months": 12,
        "termination_notice_days": 30,
        "termination_for_convenience": True,
        "sla_uptime": "99.9%",
        "sla_credits": "10% of monthly fees per 0.1% shortfall",
        "auto_renewal": True,
        "renewal_term_months": 12,
    },
]


def _format_currency(amount: int) -> str:
    """Format an integer as a dollar amount."""
    return f"${amount:,.0f}"


def _generate_contract(config: dict) -> Document:
    """Generate a synthetic contract document from a config dict."""
    doc = Document()

    style = doc.styles["Normal"]
    style.font.size = Pt(11)
    style.font.name = "Calibri"

    # Title
    doc.add_heading(config["contract_type"].upper(), level=0)

    # Preamble
    doc.add_paragraph(
        f'This {config["contract_type"]} (this "Agreement") is entered into '
        f'as of {config["effective_date"].strftime("%B %d, %Y")} '
        f'(the "Effective Date") by and between:'
    )
    doc.add_paragraph(
        f'Pleasant Secret Labs, Inc., a Delaware corporation with offices at '
        f'100 Legal Tech Lane, New York, NY 10001 ("Company"); and'
    )
    doc.add_paragraph(
        f'{config["counterparty"]}, with offices at {config["address"]} '
        f'("Counterparty").'
    )
    doc.add_paragraph(
        "WHEREAS, Company desires to engage Counterparty to provide certain "
        "services and/or software as further described herein; and"
    )
    doc.add_paragraph(
        "WHEREAS, Counterparty desires to provide such services and/or "
        "software to Company on the terms and conditions set forth herein;"
    )
    doc.add_paragraph(
        "NOW, THEREFORE, in consideration of the mutual covenants and "
        "agreements contained herein, and for other good and valuable "
        "consideration, the receipt and sufficiency of which are hereby "
        "acknowledged, the parties agree as follows:"
    )

    # Section 1: Definitions
    doc.add_heading("1. DEFINITIONS", level=1)
    doc.add_paragraph(
        '"Agreement" means this ' + config["contract_type"] + " including "
        "all exhibits and schedules attached hereto."
    )
    doc.add_paragraph(
        '"Confidential Information" means any non-public information disclosed '
        "by one party to the other in connection with this Agreement."
    )
    doc.add_paragraph(
        f'"Fees" means the total compensation payable under this Agreement, '
        f'which shall be {_format_currency(config["contract_value"])}.'
    )

    # Section 2: Term
    term_months = (
        (config["expiration_date"].year - config["effective_date"].year) * 12
        + config["expiration_date"].month
        - config["effective_date"].month
    )
    doc.add_heading("2. TERM AND RENEWAL", level=1)
    doc.add_paragraph(
        f"2.1 Initial Term. This Agreement shall commence on the Effective "
        f"Date and shall continue for an initial term of {term_months} months, "
        f'expiring on {config["expiration_date"].strftime("%B %d, %Y")} '
        f'(the "Initial Term"), unless earlier terminated in accordance with '
        f"Section 9 below."
    )
    if config["auto_renewal"]:
        doc.add_paragraph(
            f'2.2 Renewal. Upon expiration of the Initial Term, this Agreement '
            f'shall automatically renew for successive periods of '
            f'{config["renewal_term_months"]} months each '
            f'(each a "Renewal Term"), unless either party provides written '
            f'notice of non-renewal at least {config["termination_notice_days"]} '
            f'days prior to the end of the then-current term.'
        )
    else:
        doc.add_paragraph(
            "2.2 Renewal. This Agreement shall not automatically renew. "
            "Any extension or renewal shall require a written amendment "
            "signed by both parties."
        )

    # Section 3: Fees and Payment
    doc.add_heading("3. FEES AND PAYMENT", level=1)
    doc.add_paragraph(
        f"3.1 Fees. Company shall pay Counterparty total fees of "
        f'{_format_currency(config["contract_value"])} for the services '
        f"and/or software provided under this Agreement."
    )
    doc.add_paragraph(
        f"3.2 Payment Terms. All invoices shall be due and payable within "
        f'{config["payment_terms"]} days of the date of invoice '
        f'("Net {config["payment_terms"]}"). Late payments shall accrue '
        f"interest at the rate of 1.5% per month or the maximum rate "
        f"permitted by applicable law, whichever is less."
    )
    doc.add_paragraph(
        "3.3 Taxes. All fees are exclusive of taxes. Company shall be "
        "responsible for all applicable taxes, excluding taxes based on "
        "Counterparty's net income."
    )

    # Section 4: Scope of Services / License Grant
    doc.add_heading("4. SCOPE OF SERVICES", level=1)
    doc.add_paragraph(
        "4.1 Services. Counterparty shall provide the services described in "
        "Exhibit A attached hereto in accordance with the terms of this "
        "Agreement."
    )
    doc.add_paragraph(
        "4.2 Service Levels. Counterparty shall perform the services in a "
        "professional and workmanlike manner consistent with generally "
        "accepted industry standards."
    )

    # Section 5: Confidentiality
    doc.add_heading("5. CONFIDENTIALITY", level=1)
    doc.add_paragraph(
        "5.1 Obligations. Each party agrees to hold the other party's "
        "Confidential Information in strict confidence and not to disclose "
        "such information to any third party without the prior written "
        "consent of the disclosing party, except as required by law."
    )
    doc.add_paragraph(
        "5.2 Duration. The obligations of confidentiality shall survive "
        "the termination or expiration of this Agreement for a period of "
        "three (3) years."
    )

    # Section 6: Intellectual Property
    doc.add_heading("6. INTELLECTUAL PROPERTY", level=1)
    doc.add_paragraph(
        "6.1 Ownership. Each party retains all right, title, and interest "
        "in and to its pre-existing intellectual property. Any intellectual "
        "property developed solely by Counterparty in the performance of "
        "services under this Agreement shall be owned by Company."
    )

    # Section 7: Warranties
    doc.add_heading("7. WARRANTIES", level=1)
    doc.add_paragraph(
        f"7.1 Warranty Period. Counterparty warrants that the services "
        f"and/or software provided under this Agreement shall conform to "
        f"the specifications set forth herein for a period of "
        f'{config["warranty_months"]} months from the date of delivery '
        f'or acceptance (the "Warranty Period").'
    )
    doc.add_paragraph(
        "7.2 Warranty Scope. During the Warranty Period, Counterparty "
        "shall, at no additional cost to Company, correct any material "
        "defects or nonconformities in the services or software that are "
        "reported by Company in writing."
    )
    doc.add_paragraph(
        "7.3 Disclaimer. EXCEPT FOR THE EXPRESS WARRANTIES SET FORTH IN "
        "THIS SECTION 7, COUNTERPARTY MAKES NO OTHER WARRANTIES, WHETHER "
        "EXPRESS, IMPLIED, STATUTORY, OR OTHERWISE, INCLUDING ANY IMPLIED "
        "WARRANTIES OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR PURPOSE."
    )

    # Section 8: Indemnification
    doc.add_heading("8. INDEMNIFICATION", level=1)
    if config["indemnity"] == "mutual":
        doc.add_paragraph(
            "8.1 Mutual Indemnification. Each party (the 'Indemnifying Party') "
            "shall indemnify, defend, and hold harmless the other party and its "
            "officers, directors, employees, and agents (the 'Indemnified Party') "
            "from and against any and all third-party claims, damages, losses, "
            "liabilities, costs, and expenses (including reasonable attorneys' "
            "fees) arising out of or related to: (a) the Indemnifying Party's "
            "breach of this Agreement; (b) the Indemnifying Party's negligence "
            "or willful misconduct; or (c) any claim that the Indemnifying "
            "Party's materials infringe or misappropriate any third party's "
            "intellectual property rights."
        )
    else:
        doc.add_paragraph(
            f"8.1 Indemnification ({config['indemnity']}). Counterparty shall "
            "indemnify, defend, and hold harmless Company and its officers, "
            "directors, employees, and agents from and against any and all "
            "third-party claims, damages, losses, liabilities, costs, and "
            "expenses (including reasonable attorneys' fees) arising out of "
            "or related to: (a) Counterparty's breach of this Agreement; "
            "(b) Counterparty's negligence or willful misconduct; or "
            "(c) any claim that Counterparty's materials or services infringe "
            "or misappropriate any third party's intellectual property rights."
        )

    # Section 9: Limitation of Liability
    doc.add_heading("9. LIMITATION OF LIABILITY", level=1)
    doc.add_paragraph(
        f"9.1 Cap on Liability. EXCEPT AS SET FORTH IN SECTION 9.2 BELOW, "
        f"NEITHER PARTY'S AGGREGATE LIABILITY ARISING OUT OF OR RELATED TO "
        f"THIS AGREEMENT SHALL EXCEED {config['liability_cap']}."
    )
    doc.add_paragraph(
        f"9.2 Exclusions from Cap. {config['liability_cap_carveout']}"
    )
    doc.add_paragraph(
        "9.3 Exclusion of Consequential Damages. IN NO EVENT SHALL EITHER "
        "PARTY BE LIABLE FOR ANY INDIRECT, INCIDENTAL, SPECIAL, "
        "CONSEQUENTIAL, OR PUNITIVE DAMAGES, OR ANY LOSS OF PROFITS OR "
        "REVENUES, WHETHER INCURRED DIRECTLY OR INDIRECTLY, REGARDLESS OF "
        "WHETHER SUCH PARTY HAS BEEN ADVISED OF THE POSSIBILITY OF SUCH "
        "DAMAGES."
    )

    # Section 10: Termination
    doc.add_heading("10. TERMINATION", level=1)
    doc.add_paragraph(
        f"10.1 Termination for Cause. Either party may terminate this "
        f"Agreement upon {config['termination_notice_days']} days' written "
        f"notice if the other party materially breaches this Agreement and "
        f"fails to cure such breach within {config['termination_notice_days']} "
        f"days of receiving written notice thereof."
    )
    if config["termination_for_convenience"]:
        doc.add_paragraph(
            f"10.2 Termination for Convenience. Either party may terminate "
            f"this Agreement for any reason or no reason upon "
            f"{config['termination_notice_days']} days' prior written notice "
            f"to the other party."
        )
    else:
        doc.add_paragraph(
            "10.2 No Termination for Convenience. This Agreement may not be "
            "terminated for convenience. Termination is permitted only for "
            "cause as set forth in Section 10.1."
        )
    doc.add_paragraph(
        "10.3 Effect of Termination. Upon termination, all rights and "
        "obligations of the parties shall cease, except for those that by "
        "their nature should survive termination, including Sections 5, 6, "
        "8, 9, and 11."
    )

    # Section 11: SLA (if applicable)
    if config["sla_uptime"]:
        doc.add_heading("11. SERVICE LEVEL AGREEMENT", level=1)
        doc.add_paragraph(
            f"11.1 Uptime Commitment. Counterparty shall maintain a monthly "
            f"uptime percentage of at least {config['sla_uptime']} for the "
            f'services provided under this Agreement ("Uptime SLA").'
        )
        doc.add_paragraph(
            f"11.2 Service Credits. In the event that Counterparty fails to "
            f"meet the Uptime SLA in any calendar month, Company shall be "
            f"entitled to a service credit equal to {config['sla_credits']} "
            f"for each calendar month in which the Uptime SLA is not met."
        )
        doc.add_paragraph(
            "11.3 Measurement. Uptime shall be measured on a monthly basis "
            "and shall exclude scheduled maintenance windows and force "
            "majeure events."
        )
        next_section = 12
    else:
        next_section = 11

    # General Provisions
    doc.add_heading(f"{next_section}. GENERAL PROVISIONS", level=1)
    doc.add_paragraph(
        f"{next_section}.1 Governing Law. This Agreement shall be governed "
        f"by and construed in accordance with the laws of the State of "
        f"Delaware, without regard to its conflicts of law principles."
    )
    doc.add_paragraph(
        f"{next_section}.2 Entire Agreement. This Agreement constitutes the "
        f"entire agreement between the parties with respect to the subject "
        f"matter hereof and supersedes all prior and contemporaneous "
        f"understandings, agreements, representations, and warranties."
    )
    doc.add_paragraph(
        f"{next_section}.3 Amendments. This Agreement may not be amended or "
        f"modified except by a written instrument signed by both parties."
    )
    doc.add_paragraph(
        f"{next_section}.4 Notices. All notices required or permitted under "
        f"this Agreement shall be in writing and shall be deemed delivered "
        f"when sent via email with confirmation of receipt."
    )

    # Signature block
    doc.add_paragraph("")
    doc.add_paragraph("IN WITNESS WHEREOF, the parties have executed this "
                       "Agreement as of the Effective Date.")
    doc.add_paragraph("")
    doc.add_paragraph("PLEASANT SECRET LABS, INC.")
    doc.add_paragraph("By: ____________________________")
    doc.add_paragraph("Name: [Authorized Signatory]")
    doc.add_paragraph("Title: General Counsel")
    doc.add_paragraph("")
    doc.add_paragraph(config["counterparty"].upper())
    doc.add_paragraph("By: ____________________________")
    doc.add_paragraph("Name: [Authorized Signatory]")
    doc.add_paragraph("Title: VP of Sales")

    return doc


def main():
    """Generate all sample contracts."""
    SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

    for i, config in enumerate(CONTRACTS, 1):
        doc = _generate_contract(config)
        filename = (
            f"{config['counterparty'].replace(' ', '_')}_"
            f"{config['contract_type'].replace(' ', '_')}_"
            f"{config['effective_date'].isoformat()}.docx"
        )
        doc.save(str(SAMPLE_DIR / filename))
        print(f"  [{i}/{len(CONTRACTS)}] {filename}")

    print(f"\nGenerated {len(CONTRACTS)} sample contracts in {SAMPLE_DIR}")


if __name__ == "__main__":
    main()
