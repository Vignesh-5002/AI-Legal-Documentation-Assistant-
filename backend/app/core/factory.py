from abc import ABC, abstractmethod
from typing import Dict, Any, List, Tuple
from datetime import datetime, timezone

def _today_str() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%d')

class BaseDocumentGenerator(ABC):
    """
    Abstract Product in Factory Pattern.
    Represents the blueprint for all legal document generators.
    """
    @property
    @abstractmethod
    def document_type(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    @abstractmethod
    def icon_name(self) -> str:
        pass

    @property
    @abstractmethod
    def required_fields(self) -> List[Dict[str, Any]]:
        pass

    @property
    @abstractmethod
    def mandatory_statutory_clauses(self) -> List[str]:
        pass

    def validate_input(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validates that all mandatory fields are filled by user."""
        missing = []
        for field in self.required_fields:
            if field.get("required", True):
                name = field["name"]
                val = data.get(name)
                if val is None or str(val).strip() == "":
                    missing.append(f"{field['label']} is required")
        return len(missing) == 0, missing

    @abstractmethod
    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        """Returns semantic queries to retrieve matching statutory acts from RAG vector store."""
        pass

    @abstractmethod
    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        """Constructs legally grounded text based on inputs and retrieved statutory authorities."""
        pass


class RentalAgreementGenerator(BaseDocumentGenerator):
    """Concrete Product 1: Residential & Commercial Tenancy/Rental Agreement Generator."""
    @property
    def document_type(self) -> str:
        return "Rental Agreement"

    @property
    def description(self) -> str:
        return "Comprehensive tenancy lease covering monthly rent, security deposit, maintenance, notice, and quiet possession under Transfer of Property Act, 1882."

    @property
    def icon_name(self) -> str:
        return "Home"

    @property
    def required_fields(self) -> List[Dict[str, Any]]:
        return [
            {"name": "landlord_name", "label": "Landlord / Lessor Full Name", "type": "text", "placeholder": "e.g. Ramesh Chandra Sharma", "required": True},
            {"name": "landlord_address", "label": "Landlord Residential Address", "type": "text", "placeholder": "e.g. Flat 402, Green Valley Apartments, Bengaluru", "required": True},
            {"name": "tenant_name", "label": "Tenant / Lessee Full Name", "type": "text", "placeholder": "e.g. Vignesh Sundaram", "required": True},
            {"name": "tenant_address", "label": "Tenant Permanent Address", "type": "text", "placeholder": "e.g. Plot 12, Gandhi Nagar, Chennai", "required": True},
            {"name": "property_address", "label": "Leased Property Complete Address", "type": "textarea", "placeholder": "e.g. Apt 104, Tower B, Prestige Palms, Whitefield, Bengaluru - 560066", "required": True},
            {"name": "monthly_rent", "label": "Monthly Rent (₹ INR)", "type": "number", "placeholder": "e.g. 35000", "required": True},
            {"name": "security_deposit", "label": "Refundable Security Deposit (₹ INR)", "type": "number", "placeholder": "e.g. 150000", "required": True},
            {"name": "lease_duration_months", "label": "Lease Duration (Months)", "type": "number", "placeholder": "e.g. 11", "required": True},
            {"name": "commencement_date", "label": "Agreement Commencement Date", "type": "date", "placeholder": "", "required": True},
            {"name": "notice_period_days", "label": "Termination Notice Period (Days)", "type": "number", "placeholder": "e.g. 30", "required": True},
            {"name": "jurisdiction_city", "label": "Legal Jurisdiction City", "type": "text", "placeholder": "e.g. Bengaluru, Karnataka", "required": True}
        ]

    @property
    def mandatory_statutory_clauses(self) -> List[str]:
        return [
            "Demise of Premises & Tenancy Term",
            "Rent Payment Schedule & Due Date",
            "Security Deposit & Deductions/Refund Protocol",
            "Maintenance, Utilities & Municipal Charges",
            "Landlord Right of Inspection & Quiet Enjoyment",
            "Prohibition of Subletting & Commercial Use",
            "Termination, Notice Period & Handover of Vacant Possession",
            "Dispute Resolution & Jurisdiction"
        ]

    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        return [
            "Transfer of Property Act lease defined rent and rights of lessor lessee",
            "Tenancy termination notice period and determination of lease Section 106 111",
            "Security deposit refund obligations and maintenance of premises"
        ]

    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        statute_citations = "\n".join([f"- {s['act']} ({s['section']}): {s['title']}" for s in retrieved_statutes[:3]])
        return f"""RESIDENTIAL RENTAL AGREEMENT

THIS RESIDENTIAL RENTAL AGREEMENT is entered into on this {data.get('commencement_date', _today_str())} at {data.get('jurisdiction_city', 'Bengaluru')}, India:

BY AND BETWEEN:
1. {data.get('landlord_name', '[LANDLORD NAME]')}, residing at {data.get('landlord_address', '[LANDLORD ADDRESS]')} (hereinafter called the "LESSOR / LANDLORD", which expression shall unless repugnant to the context include their legal heirs, executors, administrators, and assigns) of the FIRST PART;
AND
2. {data.get('tenant_name', '[TENANT NAME]')}, residing at {data.get('tenant_address', '[TENANT ADDRESS]')} (hereinafter called the "LESSEE / TENANT", which expression shall unless repugnant to the context include their legal heirs, executors, and permitted assigns) of the SECOND PART.

WHEREAS the Lessor is the absolute owner of the premises situated at:
{data.get('property_address', '[PROPERTY ADDRESS]')} (hereinafter referred to as the "SCHEDULE PREMISES");
AND WHEREAS the Lessee has approached the Lessor to occupy the Schedule Premises for residential tenancy, and the Lessor has agreed to let out the same on the following terms and conditions.

STATUTORY REFERENCES GROUNDED (RAG KNOWLEDGE):
{statute_citations}

NOW THIS AGREEMENT WITNESSETH AND THE PARTIES AGREE AS FOLLOWS:

1. DEMISE AND LEASE PERIOD
The Lessor hereby lets out and the Lessee hereby takes on tenancy the Schedule Premises for a fixed term of {data.get('lease_duration_months', '11')} months commencing from {data.get('commencement_date', _today_str())}. The agreement may be renewed mutually in writing prior to expiration.

2. MONTHLY RENT AND CHARGES
2.1 The Lessee covenants to pay to the Lessor a monthly rent of ₹{data.get('monthly_rent', '0')} (Rupees {data.get('monthly_rent', '0')} only), payable in advance on or before the 5th day of every calendar month through bank electronic transfer or cheque.
2.2 The Lessee shall directly bear and pay all electricity, water, and broadband utility consumption charges as per actual meter readings. Regular society monthly maintenance shall be borne as mutually agreed.

3. SECURITY DEPOSIT
3.1 The Lessee has deposited with the Lessor a sum of ₹{data.get('security_deposit', '0')} (Rupees {data.get('security_deposit', '0')} only) as an interest-free refundable security deposit.
3.2 The Lessor shall refund the entire deposit to the Lessee simultaneously upon handover of vacant and peaceful physical possession, subject only to deductions for unpaid rent, electricity arrears, or documented damages beyond normal wear and tear.

4. TENANT COVENANTS AND RESTRICTIONS
4.1 The premises shall be utilized exclusively for private residential dwelling and for no illegal, hazardous, or commercial trade purposes.
4.2 The Lessee shall not sublet, assign, or part with possession of the whole or any part of the premises to any third party without prior written authorization from the Lessor.
4.3 The Lessee shall permit the Lessor or their authorized representative to enter and inspect the premises at reasonable daytime hours upon giving at least 24 hours prior written or telephonic notice.

5. LESSOR COVENANTS AND QUIET ENJOYMENT
The Lessor covenants that upon prompt payment of rent and adherence to covenants herein, the Lessee shall peacefully hold and enjoy the premises without interruption from the Lessor or persons claiming through them. Major structural repairs shall remain the responsibility of the Lessor.

6. TERMINATION AND NOTICE
6.1 Either party may terminate this tenancy by serving {data.get('notice_period_days', '30')} days' advance written notice to the other party.
6.2 In the event of default in payment of rent for two consecutive months or breach of material conditions, the Lessor reserves the right to determine the tenancy in accordance with Section 111 of the Transfer of Property Act, 1882.

7. DISPUTE RESOLUTION AND JURISDICTION
Any dispute arising out of or in connection with this Agreement shall be referred to amicable consultation, failing which the civil courts at {data.get('jurisdiction_city', 'Local Court')} shall have exclusive territorial jurisdiction.

IN WITNESS WHEREOF the Lessor and the Lessee have affixed their respective signatures on the date and year first above written.

_________________________                        _________________________
LESSOR (Landlord)                               LESSEE (Tenant)
Name: {data.get('landlord_name')}               Name: {data.get('tenant_name')}

WITNESS 1: _______________________              WITNESS 2: _______________________
"""


class NDAGenerator(BaseDocumentGenerator):
    """Concrete Product 2: Non-Disclosure Agreement (Mutual / Unilateral) Generator."""
    @property
    def document_type(self) -> str:
        return "Non-Disclosure Agreement (NDA)"

    @property
    def description(self) -> str:
        return "Protects proprietary information, trade secrets, source code, and commercial negotiations under the Indian Contract Act, 1872 and Information Technology Act, 2000."

    @property
    def icon_name(self) -> str:
        return "ShieldCheck"

    @property
    def required_fields(self) -> List[Dict[str, Any]]:
        return [
            {"name": "disclosing_party", "label": "Disclosing Party Name / Entity", "type": "text", "placeholder": "e.g. Nexus Innovations Pvt. Ltd.", "required": True},
            {"name": "disclosing_address", "label": "Disclosing Party Registered Office", "type": "text", "placeholder": "e.g. 101 Tech Park, Koramangala, Bengaluru", "required": True},
            {"name": "receiving_party", "label": "Receiving Party Name / Entity", "type": "text", "placeholder": "e.g. Alpha Solutions LLP", "required": True},
            {"name": "receiving_address", "label": "Receiving Party Registered Office", "type": "text", "placeholder": "e.g. 45 Business Bay, Mumbai, Maharashtra", "required": True},
            {"name": "purpose", "label": "Authorized Business Purpose", "type": "textarea", "placeholder": "e.g. Evaluating a strategic software partnership, joint venture, and API integration", "required": True},
            {"name": "confidential_scope", "label": "Specific Confidential Scope", "type": "textarea", "placeholder": "e.g. Technical architectures, source code, client records, financial projections, and product roadmaps", "required": True},
            {"name": "confidentiality_period_years", "label": "Confidentiality Duration (Years)", "type": "number", "placeholder": "e.g. 3", "required": True},
            {"name": "effective_date", "label": "Effective Date", "type": "date", "placeholder": "", "required": True},
            {"name": "jurisdiction_city", "label": "Governing Law & Jurisdiction City", "type": "text", "placeholder": "e.g. Bengaluru", "required": True}
        ]

    @property
    def mandatory_statutory_clauses(self) -> List[str]:
        return [
            "Definition of Confidential Information",
            "Standard of Care and Non-Disclosure Obligations",
            "Statutory Exclusions from Confidentiality",
            "Permitted Disclosures & Need-to-Know Standard",
            "Return or Destruction of Confidential Materials",
            "Term of Confidentiality & Survival",
            "Right to Injunction and Equitable Relief",
            "Governing Law & Dispute Resolution"
        ]

    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        return [
            "Information Technology Act 43A 72A sensitive data unauthorized disclosure penalty",
            "Indian Contract Act Section 27 trade secret protection restrictive covenants",
            "Specific Relief Act Section 14 41 injunction for breach of confidentiality"
        ]

    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        statute_citations = "\n".join([f"- {s['act']} ({s['section']}): {s['title']}" for s in retrieved_statutes[:3]])
        return f"""MUTUAL NON-DISCLOSURE AND CONFIDENTIALITY AGREEMENT

THIS NON-DISCLOSURE AGREEMENT (the "Agreement") is executed on this {data.get('effective_date', _today_str())} at {data.get('jurisdiction_city', 'Bengaluru')}, India:

BETWEEN:
1. {data.get('disclosing_party', '[DISCLOSING PARTY]')}, having its principal place of business at {data.get('disclosing_address', '[DISCLOSING ADDRESS]')} (hereinafter called the "DISCLOSING PARTY");
AND
2. {data.get('receiving_party', '[RECEIVING PARTY]')}, having its principal place of business at {data.get('receiving_address', '[RECEIVING ADDRESS]')} (hereinafter called the "RECEIVING PARTY").

(The Disclosing Party and Receiving Party are collectively referred to as the "Parties" and individually as a "Party".)

RECITALS:
A. The Parties desire to enter into discussions concerning {data.get('purpose', '[AUTHORIZED PURPOSE]')} (the "Purpose").
B. In furtherance of the Purpose, either Party may disclose to the other certain proprietary and non-public technical, commercial, financial, and business information.

LEGAL AUTHORITIES GROUNDED:
{statute_citations}

NOW THEREFORE, in consideration of the mutual covenants herein, the Parties agree as follows:

1. DEFINITION OF CONFIDENTIAL INFORMATION
"Confidential Information" means all non-public, proprietary information disclosed in oral, visual, electronic, or written format, including without limitation: {data.get('confidential_scope', 'proprietary designs, code, algorithms, business plans, financial records, customer databases')}, whether or not marked as confidential.

2. OBLIGATIONS OF RECEIVING PARTY
2.1 The Receiving Party covenants to hold all Confidential Information in strictest confidence, applying at least the same degree of care it uses for its own confidential assets, but not less than a reasonable degree of care.
2.2 The Receiving Party shall not copy, disclose, or disseminate Confidential Information to any third party without prior written consent, restricting access solely to its officers and key employees who have a strict "need to know" and are bound by confidentiality obligations.
2.3 The Receiving Party shall use the Confidential Information solely for the Purpose and for no other commercial benefit.

3. EXCLUSIONS FROM CONFIDENTIAL TREATMENT
Confidential Information does not include information that:
(a) is or becomes publicly available through no breach by the Receiving Party;
(b) was already rightfully known to the Receiving Party prior to disclosure without restriction;
(c) is independently developed without reference to the Disclosing Party's information; or
(d) is required to be disclosed by applicable statute or valid court order, provided prompt written notice is given to the Disclosing Party.

4. TERM AND SURVIVAL
This Agreement takes effect on {data.get('effective_date', _today_str())}. The obligations of non-disclosure and non-use shall survive for a period of {data.get('confidentiality_period_years', '3')} years from the date of disclosure; trade secrets shall remain confidential indefinitely.

5. RETURN OR DESTRUCTION OF MATERIALS
Upon written request or termination of discussions, the Receiving Party shall promptly return or certify destruction of all documents, data, and electronic copies containing Confidential Information.

6. EQUITABLE RELIEF AND INJUNCTION
The Parties acknowledge that monetary damages under Section 73 of the Indian Contract Act would be inadequate for breach of confidentiality. The Disclosing Party shall be entitled to seek immediate preliminary and permanent injunctive relief under the Specific Relief Act, 1963 without requirement of posting bond.

7. GOVERNING LAW AND JURISDICTION
This Agreement shall be governed by the laws of India. Any legal action or dispute arising hereunder shall be subject to the exclusive jurisdiction of the competent courts at {data.get('jurisdiction_city', 'Bengaluru')}.

IN WITNESS WHEREOF, the authorized representatives of the Parties have executed this Agreement.

___________________________________             ___________________________________
For {data.get('disclosing_party')}               For {data.get('receiving_party')}
Name: Authorized Signatory                      Name: Authorized Signatory
Title: Director / Officer                       Title: Director / Officer
"""


class EmploymentContractGenerator(BaseDocumentGenerator):
    """Concrete Product 3: Employment Agreement Generator."""
    @property
    def document_type(self) -> str:
        return "Employment Contract"

    @property
    def description(self) -> str:
        return "Complete employment agreement defining compensation, probation, intellectual property assignment, post-employment non-solicitation, and termination protocols."

    @property
    def icon_name(self) -> str:
        return "Briefcase"

    @property
    def required_fields(self) -> List[Dict[str, Any]]:
        return [
            {"name": "company_name", "label": "Employer / Company Legal Name", "type": "text", "placeholder": "e.g. Apex Software Technologies Pvt. Ltd.", "required": True},
            {"name": "company_address", "label": "Company Registered Address", "type": "text", "placeholder": "e.g. 7th Floor, Cyber Towers, Hitec City, Hyderabad", "required": True},
            {"name": "employee_name", "label": "Employee Full Legal Name", "type": "text", "placeholder": "e.g. Ananya Sen", "required": True},
            {"name": "employee_address", "label": "Employee Residential Address", "type": "text", "placeholder": "e.g. Flat 301, Lakeview Residency, Gachibowli, Hyderabad", "required": True},
            {"name": "designation", "label": "Job Title / Designation", "type": "text", "placeholder": "e.g. Senior Full Stack Engineer", "required": True},
            {"name": "annual_ctc", "label": "Annual CTC Compensation (₹ INR)", "type": "number", "placeholder": "e.g. 1800000", "required": True},
            {"name": "joining_date", "label": "Date of Joining", "type": "date", "placeholder": "", "required": True},
            {"name": "probation_months", "label": "Probation Period (Months)", "type": "number", "placeholder": "e.g. 6", "required": True},
            {"name": "notice_period_days", "label": "Termination Notice Period (Days)", "type": "number", "placeholder": "e.g. 60", "required": True},
            {"name": "jurisdiction_city", "label": "Governing Jurisdiction City", "type": "text", "placeholder": "e.g. Hyderabad, Telangana", "required": True}
        ]

    @property
    def mandatory_statutory_clauses(self) -> List[str]:
        return [
            "Appointment, Role & Duties",
            "Probation, Performance Review & Confirmation",
            "Compensation, Deductions & Statutory Benefits",
            "Intellectual Property Assignment (Work-Made-For-Hire)",
            "Confidentiality & Non-Disclosure of Proprietary Code",
            "Non-Solicitation & Restrictive Covenants (Section 27 Compliant)",
            "Termination Protocol (With & Without Cause)",
            "Dispute Resolution & Governing Law"
        ]

    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        return [
            "Indian Contract Act Section 27 non compete clause void non solicitation enforceable",
            "Copyright Act Section 17 work made for hire employer ownership of IP",
            "Notice of termination probation and employment standing orders"
        ]

    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        statute_citations = "\n".join([f"- {s['act']} ({s['section']}): {s['title']}" for s in retrieved_statutes[:3]])
        return f"""EMPLOYMENT AGREEMENT

THIS EMPLOYMENT AGREEMENT (the "Agreement") is made and entered into on this {data.get('joining_date', _today_str())} at {data.get('jurisdiction_city', 'Hyderabad')}, India:

BY AND BETWEEN:
{data.get('company_name', '[COMPANY NAME]')}, a company incorporated under the Companies Act, having its registered office at {data.get('company_address', '[COMPANY ADDRESS]')} (hereinafter called the "COMPANY / EMPLOYER");
AND
{data.get('employee_name', '[EMPLOYEE NAME]')}, residing at {data.get('employee_address', '[EMPLOYEE ADDRESS]')} (hereinafter called the "EMPLOYEE").

STATUTORY FRAMEWORK GROUNDED:
{statute_citations}

NOW IT IS HEREBY MUTUALLY AGREED AS FOLLOWS:

1. APPOINTMENT AND PROBATION
1.1 The Company appoints the Employee to the position of {data.get('designation', '[DESIGNATION]')}, commencing on {data.get('joining_date', _today_str())}.
1.2 The Employee shall be on probation for an initial period of {data.get('probation_months', '6')} months. Upon satisfactory review, the Company will issue written confirmation. During probation, either party may terminate with 15 days' notice.

2. COMPENSATION AND REMUNERATION
The Employee shall receive an aggregate Cost-to-Company (CTC) compensation of ₹{data.get('annual_ctc', '0')} per annum, payable in monthly installments subject to statutory deductions including Income Tax (TDS), Provident Fund, and Professional Tax.

3. INTELLECTUAL PROPERTY ASSIGNMENT (WORK-MADE-FOR-HIRE)
3.1 In accordance with Section 17 of the Indian Copyright Act, 1957, all inventions, software code, architectures, designs, and patentable work created by the Employee during the course of employment shall constitute "works made for hire" and shall exclusively belong to the Company.
3.2 The Employee hereby irrevocably assigns all worldwide right, title, and interest in such intellectual property to the Company and waives all moral rights therein.

4. CONFIDENTIALITY AND NON-DISCLOSURE
The Employee shall keep confidential all non-public technical specifications, trade secrets, customer data, and commercial processes of the Company both during and after cessation of employment.

5. NON-SOLICITATION AND RESTRICTIVE COVENANTS
5.1 In compliance with Section 27 of the Indian Contract Act, 1872, the Employee covenants that for a period of 12 months post cessation of employment, the Employee shall not directly or indirectly solicit, recruit, or entice away any employee, customer, vendor, or client of the Company.

6. TERMINATION OF EMPLOYMENT
6.1 Following probation, either party may terminate employment by giving {data.get('notice_period_days', '60')} days' advance written notice or payment of basic salary in lieu thereof.
6.2 The Company reserves the right to terminate employment immediately without notice or compensation in cases of gross misconduct, fraud, insubordination, or material breach of confidentiality.

7. GOVERNING LAW AND JURISDICTION
This Agreement shall be governed by the laws of India. Courts at {data.get('jurisdiction_city', 'Hyderabad')} shall have exclusive jurisdiction.

IN WITNESS WHEREOF the Parties have executed this Employment Agreement.

___________________________________             ___________________________________
For {data.get('company_name')}                   EMPLOYEE
Name: Authorized HR Director                    Name: {data.get('employee_name')}
"""


class ServiceAgreementGenerator(BaseDocumentGenerator):
    """Concrete Product 4: Professional Service Agreement / Master Services Agreement (MSA)."""
    @property
    def document_type(self) -> str:
        return "Service Agreement"

    @property
    def description(self) -> str:
        return "B2B commercial service contract outlining Scope of Work (SOW), SLA benchmarks, milestone disbursements, IP transfer, and mutual indemnification."

    @property
    def icon_name(self) -> str:
        return "Handshake"

    @property
    def required_fields(self) -> List[Dict[str, Any]]:
        return [
            {"name": "client_name", "label": "Client Legal Entity Name", "type": "text", "placeholder": "e.g. Horizon Retail Solutions Ltd.", "required": True},
            {"name": "client_address", "label": "Client Registered Address", "type": "text", "placeholder": "e.g. Level 4, Bandra Kurla Complex, Mumbai", "required": True},
            {"name": "provider_name", "label": "Service Provider Entity Name", "type": "text", "placeholder": "e.g. CloudMatrix Digital Agency LLP", "required": True},
            {"name": "provider_address", "label": "Service Provider Office Address", "type": "text", "placeholder": "e.g. Indiranagar 100ft Road, Bengaluru", "required": True},
            {"name": "scope_of_work", "label": "Detailed Scope of Services & Deliverables", "type": "textarea", "placeholder": "e.g. Cloud ERP migration, custom microservices development, and maintenance support", "required": True},
            {"name": "total_fee", "label": "Total Service Contract Value (₹ INR)", "type": "number", "placeholder": "e.g. 1250000", "required": True},
            {"name": "payment_terms", "label": "Payment Milestone Schedule", "type": "text", "placeholder": "e.g. 30% advance, 40% on UAT delivery, 30% on go-live sign-off", "required": True},
            {"name": "commencement_date", "label": "Service Start Date", "type": "date", "placeholder": "", "required": True},
            {"name": "jurisdiction_city", "label": "Arbitration & Jurisdiction City", "type": "text", "placeholder": "e.g. Mumbai, Maharashtra", "required": True}
        ]

    @property
    def mandatory_statutory_clauses(self) -> List[str]:
        return [
            "Scope of Services & Deliverables",
            "Payment Milestones, Invoicing & Tax (GST)",
            "Independent Contractor Status",
            "Intellectual Property Rights & Deliverables Assignment",
            "Warranties, Service Standards & SLAs",
            "Indemnification & Limitation of Liability",
            "Term, Suspension & Termination for Cause",
            "Arbitration & Governing Law"
        ]

    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        return [
            "Contract of indemnity Section 124 125 service provider breach limitation of liability",
            "Arbitration and Conciliation Act Section 7 commercial dispute resolution clause",
            "Independent contractor status and IP assignment contract for service"
        ]

    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        statute_citations = "\n".join([f"- {s['act']} ({s['section']}): {s['title']}" for s in retrieved_statutes[:3]])
        return f"""MASTER SERVICE AGREEMENT (MSA)

THIS PROFESSIONAL SERVICE AGREEMENT is entered into on this {data.get('commencement_date', _today_str())} at {data.get('jurisdiction_city', 'Mumbai')}, India:

BY AND BETWEEN:
{data.get('client_name', '[CLIENT NAME]')}, having its principal place of business at {data.get('client_address', '[CLIENT ADDRESS]')} (hereinafter called the "CLIENT");
AND
{data.get('provider_name', '[PROVIDER NAME]')}, having its office at {data.get('provider_address', '[PROVIDER ADDRESS]')} (hereinafter called the "SERVICE PROVIDER").

STATUTORY FOUNDATION (RAG KNOWLEDGE):
{statute_citations}

NOW THEREFORE THE PARTIES AGREE AS FOLLOWS:

1. SCOPE OF SERVICES
The Service Provider agrees to perform the services and deliver the milestones set forth below:
{data.get('scope_of_work', '[SCOPE OF SERVICES]')}. All deliverables shall be rendered in a professional, workmanlike manner meeting prevailing industry standards.

2. FEES AND PAYMENT TERMS
2.1 In consideration of satisfactory services, the Client shall pay an aggregate fee of ₹{data.get('total_fee', '0')} (plus applicable GST).
2.2 Payment shall be disbursed in accordance with the milestone schedule: {data.get('payment_terms', '30 days net upon invoice')}.

3. INDEPENDENT CONTRACTOR RELATIONSHIP
The Service Provider is an independent contractor and nothing herein creates any partnership, joint venture, agency, or employer-employee relationship.

4. INTELLECTUAL PROPERTY RIGHTS
Upon receipt of full payment, all customized bespoke deliverables and documentation shall become the sole property of the Client. Pre-existing proprietary tools and background IP of the Service Provider remain the property of the Provider, with a perpetual royalty-free license granted to Client to use the deliverables.

5. WARRANTIES AND INDEMNIFICATION
5.1 The Service Provider warrants that its services and deliverables do not infringe any third-party intellectual property rights.
5.2 Each party agrees to indemnify and hold harmless the other party from third-party claims arising out of gross negligence, fraud, or willful misconduct.
5.3 To the maximum extent permitted by law, neither party's aggregate liability under this agreement shall exceed the total fees paid under this Agreement during the preceding 12 months.

6. TERMINATION
Either party may terminate this Agreement upon 30 days' written notice, or immediately upon written notice if the other party commits a material breach and fails to cure such breach within 15 days of receiving notice.

7. ARBITRATION AND GOVERNING LAW
Any dispute shall be referred to arbitration by a sole arbitrator mutually appointed in accordance with the Arbitration and Conciliation Act, 1996. The seat and venue shall be {data.get('jurisdiction_city', 'Mumbai')}.

IN WITNESS WHEREOF the Parties hereto have signed this Agreement.

___________________________________             ___________________________________
For {data.get('client_name')}                    For {data.get('provider_name')}
Authorized Signatory                            Authorized Signatory
"""


class PartnershipAgreementGenerator(BaseDocumentGenerator):
    """Concrete Product 5: Partnership Deed / Agreement Generator."""
    @property
    def document_type(self) -> str:
        return "Partnership Agreement"

    @property
    def description(self) -> str:
        return "Formal partnership deed governing capital contribution, profit & loss ratios, partner drawings, retirement, and dissolution under Indian Partnership Act, 1932."

    @property
    def icon_name(self) -> str:
        return "Users"

    @property
    def required_fields(self) -> List[Dict[str, Any]]:
        return [
            {"name": "firm_name", "label": "Partnership Firm Name", "type": "text", "placeholder": "e.g. Apex Legal Tech Partners", "required": True},
            {"name": "principal_office", "label": "Principal Place of Business", "type": "text", "placeholder": "e.g. 501 Commerce Centre, MG Road, Pune, Maharashtra", "required": True},
            {"name": "partner1_name", "label": "First Partner Full Legal Name", "type": "text", "placeholder": "e.g. Rohan Verma", "required": True},
            {"name": "partner1_capital", "label": "First Partner Capital Contribution (₹ INR)", "type": "number", "placeholder": "e.g. 500000", "required": True},
            {"name": "partner2_name", "label": "Second Partner Full Legal Name", "type": "text", "placeholder": "e.g. Priya Kulkarni", "required": True},
            {"name": "partner2_capital", "label": "Second Partner Capital Contribution (₹ INR)", "type": "number", "placeholder": "e.g. 500000", "required": True},
            {"name": "business_nature", "label": "Nature of Partnership Business", "type": "textarea", "placeholder": "e.g. Digital consulting, IT services, and SaaS implementation", "required": True},
            {"name": "profit_sharing_ratio", "label": "Profit & Loss Sharing Ratio", "type": "text", "placeholder": "e.g. 50:50 (Equal sharing)", "required": True},
            {"name": "commencement_date", "label": "Deed Execution Date", "type": "date", "placeholder": "", "required": True},
            {"name": "jurisdiction_city", "label": "Governing Jurisdiction City", "type": "text", "placeholder": "e.g. Pune, Maharashtra", "required": True}
        ]

    @property
    def mandatory_statutory_clauses(self) -> List[str]:
        return [
            "Name of Firm & Principal Business Office",
            "Capital Contributions & Interest on Capital",
            "Profit and Loss Sharing Distribution",
            "Management Duties & Working Partner Remuneration",
            "Bank Account Operation & Signing Powers",
            "Admission of New Partners & Retirement Protocols",
            "Dissolution of Partnership & Valuation of Goodwill",
            "Arbitration & Dispute Resolution"
        ]

    def get_statutory_queries(self, data: Dict[str, Any]) -> List[str]:
        return [
            "Indian Partnership Act Section 4 11 definition of partnership mutual rights duties",
            "Partnership Act Section 13 39 profit sharing ratio capital contribution dissolution",
            "Settlement of accounts between partners after dissolution Section 48"
        ]

    def build_structured_draft(self, data: Dict[str, Any], retrieved_statutes: List[Dict[str, Any]]) -> str:
        statute_citations = "\n".join([f"- {s['act']} ({s['section']}): {s['title']}" for s in retrieved_statutes[:3]])
        return f"""DEED OF PARTNERSHIP

THIS DEED OF PARTNERSHIP is made and executed on this {data.get('commencement_date', _today_str())} at {data.get('jurisdiction_city', 'Pune')}, India:

BY AND BETWEEN:
1. {data.get('partner1_name', '[PARTNER 1 NAME]')}, (hereinafter called the "FIRST PARTNER");
AND
2. {data.get('partner2_name', '[PARTNER 2 NAME]')}, (hereinafter called the "SECOND PARTNER").

WHEREAS the Partners have mutually resolved to combine their capital, technical expertise, and commercial goodwill to carry on business under the provisions of the Indian Partnership Act, 1932.

STATUTORY FOUNDATION (RAG GROUNDING):
{statute_citations}

NOW THIS DEED WITNESSETH AND THE PARTIES AGREE AS FOLLOWS:

1. NAME AND PLACE OF BUSINESS
1.1 The business of the partnership shall be carried on under the firm name and style of: M/S {data.get('firm_name', '[FIRM NAME]')}.
1.2 The principal office of the firm shall be situated at: {data.get('principal_office', '[PRINCIPAL OFFICE]')}.

2. NATURE OF BUSINESS
The firm shall engage in the business of: {data.get('business_nature', '[NATURE OF BUSINESS]')}, and such other allied business activities as the partners may mutually decide in writing.

3. CAPITAL CONTRIBUTIONS
3.1 The initial capital of the firm shall be contributed as follows:
    - First Partner ({data.get('partner1_name')}): ₹{data.get('partner1_capital', '0')}
    - Second Partner ({data.get('partner2_name')}): ₹{data.get('partner2_capital', '0')}
3.2 Any additional capital introduced shall carry simple interest at the rate prescribed under Section 40(b) of the Income Tax Act, 1961 (currently up to 12% per annum).

4. PROFIT AND LOSS SHARING
The net profits and losses of the partnership, after deduction of all operating expenses, taxes, and partner interest, shall be divided between the Partners in the agreed ratio of: {data.get('profit_sharing_ratio', '50:50')}.

5. MANAGEMENT AND BANK ACCOUNTS
5.1 Both partners shall actively devote their time and attention to the conduct of the firm's business with utmost good faith.
5.2 The firm's bank account shall be maintained in a scheduled bank and shall be operated jointly by both partners for transactions exceeding agreed thresholds.

6. RETIREMENT AND ADMISSION OF PARTNERS
6.1 A partner may retire by giving not less than 60 days' written notice to the other partner.
6.2 No new partner shall be inducted without unanimous written concurrence of all existing partners.

7. DISSOLUTION AND SETTLEMENT OF ACCOUNTS
Upon dissolution, the assets of the firm shall be liquidated and accounts settled in accordance with Section 48 of the Indian Partnership Act, 1932, paying off outside liabilities first and distributing remaining proceeds according to capital shares.

8. ARBITRATION
All disputes arising out of this Partnership Deed shall be referred to arbitration in accordance with the Arbitration and Conciliation Act, 1996, with the seat at {data.get('jurisdiction_city', 'Pune')}.

IN WITNESS WHEREOF the Partners hereto have signed this Deed of Partnership.

___________________________________             ___________________________________
FIRST PARTNER                                   SECOND PARTNER
Name: {data.get('partner1_name')}               Name: {data.get('partner2_name')}

WITNESS 1: ________________________             WITNESS 2: ________________________
"""


# ----------------- Document Factory (Creator) -----------------

class DocumentFactory:
    """
    Factory Pattern Implementation.
    Encapsulates object creation logic for legal document generators.
    Allows client code to remain decoupled from concrete document implementations.
    """
    _generators: Dict[str, type] = {
        "Rental Agreement": RentalAgreementGenerator,
        "Non-Disclosure Agreement (NDA)": NDAGenerator,
        "Employment Contract": EmploymentContractGenerator,
        "Service Agreement": ServiceAgreementGenerator,
        "Partnership Agreement": PartnershipAgreementGenerator,
    }

    # Aliases to support quick string lookups
    _aliases: Dict[str, str] = {
        "rental": "Rental Agreement",
        "nda": "Non-Disclosure Agreement (NDA)",
        "employment": "Employment Contract",
        "service": "Service Agreement",
        "partnership": "Partnership Agreement"
    }

    @classmethod
    def create(cls, document_type: str) -> BaseDocumentGenerator:
        """
        Factory method instantiating the concrete generator.
        Demonstrates Factory Pattern dynamically.
        """
        normalized = cls._aliases.get(document_type.lower().strip(), document_type)
        generator_class = cls._generators.get(normalized)
        if not generator_class:
            valid_types = list(cls._generators.keys())
            raise ValueError(f"Unknown document type '{document_type}'. Supported types: {valid_types}")
        return generator_class()

    @classmethod
    def list_supported_documents(cls) -> List[Dict[str, Any]]:
        """Returns metadata for all available document types."""
        results = []
        for name, gen_cls in cls._generators.items():
            instance = gen_cls()
            results.append({
                "type": instance.document_type,
                "description": instance.description,
                "icon": instance.icon_name,
                "mandatory_clauses_count": len(instance.mandatory_statutory_clauses),
                "required_fields_count": len(instance.required_fields),
                "fields": instance.required_fields,
                "clauses": instance.mandatory_statutory_clauses
            })
        return results
