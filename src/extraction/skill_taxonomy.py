"""Curated, conservative skill and certification vocabulary for SkillMatch BD.

Only explicit vocabulary matches are emitted. Generic responsibility verbs are
not treated as skills. Add aliases here when validation finds a new real term.
"""
from __future__ import annotations
import re
from typing import Dict, Iterable, List

# canonical name -> aliases. Canonical names are stable identifiers in CSV output.
SKILL_ALIASES: Dict[str, List[str]] = {
    # Design / product
    "figma": ["figma"], "ui/ux design": ["ui/ux", "ui ux", "user interface design", "user experience design"],
    "ui/ux strategies": ["ui/ux strategies", "ui ux strategies", "ux strategies"],
    "interaction design": ["interaction design"], "graphic design": ["graphic design"],
    "mobile application design": ["mobile application design", "mobile app design"],
    "web design": ["web design", "website design"], "prototyping": ["prototyping", "prototype design"],
    "design systems": ["design system", "design systems"], "usability testing": ["usability testing", "user testing"],
    "adobe photoshop": ["adobe photoshop", "photoshop"], "adobe illustrator": ["adobe illustrator", "illustrator"],
    "adobe xd": ["adobe xd"], "sketch": ["sketch app"], "wireframing": ["wireframing", "wireframes"],
    "user research": ["user research", "ux research"], "visual design": ["visual design"],
    # Programming / software
    "python": ["python"], "java": ["java"], "javascript": ["javascript", "java script"],
    "typescript": ["typescript"], "c": ["c programming", " c language"], "c++": ["c++", "cpp"],
    "c#": ["c#", "c sharp"], ".net": [".net", "dotnet"], "php": ["php"], "laravel": ["laravel"],
    "django": ["django"], "flask": ["flask"], "react": ["react", "react.js", "reactjs"],
    "angular": ["angular", "angular.js"], "vue.js": ["vue.js", "vuejs"], "node.js": ["node.js", "nodejs"],
    "html": ["html", "html5"], "css": ["css", "css3"], "html and css": ["html and css", "html & css"],
    "rest api": ["rest api", "restful api"], "graphql": ["graphql"], "git": ["git", "github", "gitlab"],
    "software testing": ["software testing", "qa testing", "quality assurance"], "selenium": ["selenium"],
    "agile": ["agile"], "scrum": ["scrum"], "microservices": ["microservices", "micro-services"],
    # Data / databases / AI
    "sql": ["sql"], "mysql": ["mysql"], "postgresql": ["postgresql", "postgres"], "oracle database": ["oracle database", "oracle db"],
    "mongodb": ["mongodb", "mongo db"], "database management": ["database management", "database administration"],
    "data analysis": ["data analysis", "data analytics"], "data visualization": ["data visualization"],
    "power bi": ["power bi"], "tableau": ["tableau"], "microsoft excel": ["microsoft excel", "ms excel", "excel"],
    "machine learning": ["machine learning"], "deep learning": ["deep learning"], "natural language processing": ["natural language processing", "nlp"],
    "artificial intelligence": ["artificial intelligence", " ai "], "tensorflow": ["tensorflow"], "pytorch": ["pytorch"],
    "pandas": ["pandas"], "numpy": ["numpy"],
    # Network / infrastructure / security
    "networking": ["networking", "computer networking"], "network administration": ["network administration"],
    "routing": ["routing"], "switching": ["switching"], "cisco": ["cisco"], "mikrotik": ["mikrotik"],
    "firewall": ["firewall", "firewall management"], "network security": ["network security"],
    "cybersecurity": ["cybersecurity", "cyber security", "information security"], "penetration testing": ["penetration testing", "penetration test", "pentesting"],
    "vulnerability assessment": ["vulnerability assessment", "vulnerability scanning"], "siem": ["siem"],
    "linux": ["linux"], "ubuntu": ["ubuntu"], "red hat enterprise linux": ["red hat enterprise linux", "rhel", "redhat"],
    "windows server": ["windows server"], "active directory": ["active directory", " ad administration"],
    "system administration": ["system administration", "systems administration"], "technical support": ["technical support", "it support"],
    "troubleshooting": ["troubleshooting"], "virtualization": ["virtualization"], "vmware": ["vmware"],
    "virtualbox": ["virtualbox"], "docker": ["docker"], "kubernetes": ["kubernetes"],
    "aws": ["aws", "amazon web services"], "microsoft azure": ["microsoft azure", "azure"], "microsoft 365": ["microsoft 365", "office 365", "m365"],
    "powershell": ["powershell", "power shell"], "bash scripting": ["bash scripting", "shell scripting", "bash"],
    # Engineering / CAD / lab
    "autocad": ["autocad", "auto cad"], "solidworks": ["solidworks"], "matlab": ["matlab"],
    "simulink": ["simulink"], "proteus": ["proteus"], "ni multisim": ["ni multisim", "multisim"],
    "ltspice": ["ltspice"], "orcad": ["orcad", "pspice"], "altium designer": ["altium designer", "altium"],
    "vivado": ["vivado"], "quartus": ["quartus"], "arduino": ["arduino", "arduino ide"],
    "stm32cubeide": ["stm32cubeide"], "keil uvision": ["keil uvision", "keil"],
    "electrical engineering": ["electrical engineering"], "electronics": ["electronics", "electronic circuit design"],
    "circuit design": ["circuit design", "electronic design"], "plc programming": ["plc programming", "plc", "programmable logic controller"],
    "scada": ["scada", "supervisory control and data acquisition"], "hmi": ["hmi", "human machine interface"],
    "vfd": ["vfd", "variable frequency drive", "inverter drive"], "industrial automation": ["industrial automation", "factory automation", "process automation"],
    "motor control": ["motor control", "motor controlling", "motor controller"], "relay logic": ["relay logic"],
    "electrical maintenance": ["electrical maintenance", "industrial electrical maintenance"],
    "electrical installation": ["electrical installation", "electrical wiring"],
    "solar pv": ["solar pv", "solar photovoltaic", "solar electrical system"],
    "etap": ["etap"], "equipment calibration": ["equipment calibration", "calibration"],
    "occupational health and safety": ["occupational health and safety", "ohs", "workplace safety"],
    "technical training": ["technical training", "tvET", "technical education"],
    "competency based assessment": ["competency based assessment", "cbam", "competency-based assessment"],
    # Business / operations (explicit professional skills, not generic verbs)
    "accounting": ["accounting"], "financial analysis": ["financial analysis"], "financial reporting": ["financial reporting"],
    "budgeting": ["budgeting", "budget preparation"], "auditing": ["auditing", "audit"],
    "sales": ["sales"], "marketing": ["marketing"], "digital marketing": ["digital marketing"],
    "seo": ["seo", "search engine optimization"], "content writing": ["content writing", "copywriting"],
    "customer service": ["customer service", "customer care"], "project management": ["project management"],
    "human resource management": ["human resource management", "hr management"], "supply chain management": ["supply chain management"],
    "inventory management": ["inventory management"], "business analysis": ["business analysis"],
    "communication": ["communication skills", "written communication", "verbal communication"],
    "teamwork": ["teamwork", "team work"], "leadership": ["leadership"], "problem solving": ["problem solving", "problem-solving"],
}

# Additional cross-industry terms frequently found in Bangladesh job circulars.
SKILL_ALIASES.update({
    # Construction, architecture and manufacturing
    "revit": ["revit", "autodesk revit"], "etabs": ["etabs"], "staad pro": ["staad pro", "staad.pro"],
    "sketchup": ["sketchup"], "quantity surveying": ["quantity surveying", "quantity survey"],
    "boq preparation": ["boq preparation", "bill of quantities"], "construction management": ["construction management"],
    "structural design": ["structural design"], "site supervision": ["site supervision"],
    "quality control": ["quality control", "qc"], "production planning": ["production planning"],
    "garment merchandising": ["garment merchandising", "apparel merchandising", "merchandising"],
    "occupational health and safety": ["occupational health and safety", "ohs", "hse"],
    # Finance, procurement and administration
    "procurement": ["procurement", "strategic sourcing"], "vendor management": ["vendor management"],
    "logistics": ["logistics"], "import export documentation": ["import export documentation", "import-export documentation"],
    "customs clearance": ["customs clearance"], "vat": ["vat", "value added tax"], "taxation": ["taxation", "tax preparation"],
    "payroll": ["payroll"], "bookkeeping": ["bookkeeping"], "financial accounting": ["financial accounting"],
    "quickbooks": ["quickbooks"], "tally": ["tally erp", "tally"], "sap": ["sap erp", "sap"], "erp": ["enterprise resource planning", "erp"],
    "microsoft word": ["microsoft word", "ms word"], "microsoft powerpoint": ["microsoft powerpoint", "ms powerpoint"],
    "microsoft outlook": ["microsoft outlook", "ms outlook"], "microsoft teams": ["microsoft teams"],
    "sharepoint": ["sharepoint"], "office administration": ["office administration", "administrative support"],
    "records management": ["records management", "document control"],
    # Education and healthcare
    "teaching": ["teaching", "instructional delivery"], "curriculum development": ["curriculum development"],
    "lesson planning": ["lesson planning"], "classroom management": ["classroom management"],
    "student counseling": ["student counseling", "student counselling"], "academic administration": ["academic administration"],
    "research methodology": ["research methodology"], "patient care": ["patient care"],
    "clinical assessment": ["clinical assessment"], "nursing": ["nursing"], "phlebotomy": ["phlebotomy"],
    "laboratory testing": ["laboratory testing", "medical laboratory testing"], "medical records": ["medical records"],
    "infection control": ["infection control"], "pharmacology": ["pharmacology"], "first aid": ["first aid"],
})

# DevOps / cloud / platform engineering vocabulary (added after validating the
# Indetechs Senior DevOps Engineer circular, Bdjobs ID 1560961).
SKILL_ALIASES.update({
    "devops": ["devops", "dev ops"],
    "devops cloud": ["devops cloud"],
    "ci/cd": ["ci/cd", "continuous integration", "continuous delivery", "continuous deployment"],
    "github actions": ["github actions"], "gitlab ci": ["gitlab ci"], "argocd": ["argocd", "argo cd"],
    "helm": ["helm"], "terraform": ["terraform"], "pulumi": ["pulumi"], "ansible": ["ansible"],
    "infrastructure as code": ["infrastructure as code", "iac"],
    "container orchestration": ["container orchestration"], "cloud computing": ["cloud computing", "cloud-agnostic"],
    "gcp": ["gcp", "google cloud platform"], "prometheus": ["prometheus"], "grafana": ["grafana"],
    "loki": ["loki"], "elk stack": ["elk", "elk stack"], "monitoring and observability": ["monitoring", "observability", "alerting"],
    "auto scaling": ["auto-scaling", "autoscaling", "auto scaling", "pre-scaling"],
    "single sign-on": ["single sign-on", "sso"], "oidc": ["oidc", "openid connect"], "saml": ["saml", "saml 2.0"],
    "tls": ["tls", "transport layer security"], "secrets management": ["secrets management"],
    "gdpr compliance": ["gdpr"], "espr compliance": ["espr"], "disaster recovery": ["disaster recovery"],
    "backup management": ["backups", "backup management"], "encryption": ["encryption"],
    "network policies": ["network policies", "network policy"], "dependency scanning": ["dependency scanning"],
    "catena-x": ["catena-x", "catena x"], "gaia-x": ["gaia-x", "gaia x"],
    "ids ecosystem integration": ["ids", "international data spaces"],
    "it infrastructure": ["it infrastructure", "infrastructure automation"],
})


# Expanded cross-industry and platform engineering vocabulary. Canonical labels are
# intentionally normalized; aliases retain common spellings found in job circulars.
SKILL_ALIASES.update({
    "aws": ["aws", "amazon web services"],
    "microsoft azure": ["microsoft azure", "azure", "ms azure"],
    "kubernetes": ["kubernetes", "k8s"],
    "docker": ["docker", "docker containers"],
    "dns": ["dns", "domain name system"],
    "oauth": ["oauth", "oauth 2.0", "oauth2"],
    "oauth2": ["oauth2", "oauth 2.0"],
    "network implementation": ["network implementation", "network deployment"],
    "network policies": ["network policies", "network policy"],
    "image scanning": ["image scanning", "container image scanning"],
    "dependency scanning": ["dependency scanning", "software composition analysis"],
    "backup and disaster recovery": ["backup and disaster recovery", "disaster recovery"],
    "secrets management": ["secrets management", "secret management"],
    "tls certificates": ["tls certificates", "tls certificate", "ssl certificates", "ssl certificate"],
    "cloud infrastructure": ["cloud infrastructure", "cloud-hosted infrastructure"],
    "on-premises infrastructure": ["on-premise", "on-premises", "on premise"],
    "capacity planning": ["capacity planning", "capacity management"],
    "cost optimization": ["cost optimization", "cloud cost optimization", "finops"],
    "gitops": ["gitops", "git ops"],
    "argocd": ["argocd", "argo cd"],
    "github actions": ["github actions"],
    "gitlab ci": ["gitlab ci", "gitlab pipelines"],
    "jenkins": ["jenkins"],
    "azure devops": ["azure devops"],
    "circleci": ["circleci", "circle ci"],
    "bitbucket pipelines": ["bitbucket pipelines"],
    "containerization": ["containerization", "containerisation"],
    "service mesh": ["service mesh", "istio", "linkerd"],
    "load balancing": ["load balancing", "load balancer"],
    "reverse proxy": ["reverse proxy", "nginx", "apache http server"],
    "linux administration": ["linux administration", "linux system administration"],
    "windows administration": ["windows administration", "windows server administration"],
    "cloud security": ["cloud security"],
    "security compliance": ["security compliance", "compliance controls"],
    "gdpr compliance": ["gdpr", "gdpr compliance"],
    "espr compliance": ["espr", "espr compliance"],
    "audit logging": ["audit logging", "auditability"],
    "secure logging": ["secure logging"],
    "encryption": ["encryption", "data encryption"],
    "monitoring and observability": ["monitoring", "observability", "alerting", "monitoring systems"],
    "prometheus": ["prometheus"],
    "grafana": ["grafana"],
    "loki": ["loki"],
    "elk stack": ["elk", "elk stack", "elasticsearch logstash kibana"],
    "catena-x": ["catena-x", "catena x"],
    "gaia-x": ["gaia-x", "gaia x"],
    "international data spaces": ["international data spaces", "ids ecosystem"],
    "single sign-on": ["single sign-on", "single sign on", "sso"],
    "oidc": ["oidc", "openid connect"],
    "saml": ["saml", "saml 2.0"],
    "terraform": ["terraform"],
    "pulumi": ["pulumi"],
    "ansible": ["ansible"],
    "helm": ["helm"],
    "infrastructure as code": ["infrastructure as code", "iac"],
    "auto scaling": ["auto-scaling", "autoscaling", "auto scaling", "pre-scaling", "pre scaling"],
    "cloud-agnostic architecture": ["cloud-agnostic", "cloud agnostic"],
    "technical documentation": ["technical documentation", "technical reports"],
    "project reporting": ["project reporting", "project deliverables"],
})


CERTIFICATION_ALIASES: Dict[str, List[str]] = {
    "ccna": ["ccna"], "comptia security+": ["comptia security+", "security+"],
    "comptia network+": ["comptia network+", "network+"], "comptia a+": ["comptia a+"],
    "az-900": ["az-900", "azure fundamentals"], "az-104": ["az-104", "azure administrator associate"],
    "aws solutions architect": ["aws solutions architect"], "aws cloud practitioner": ["aws cloud practitioner"],
    "rhcsa": ["rhcsa"], "pmp": ["pmp", "project management professional"], "cissp": ["cissp"],
    "cisa": ["cisa"], "mtcna": ["mtcna"], "mtcre": ["mtcre"], "itil": ["itil"],
    "ceh": ["ceh", "certified ethical hacker"], "microsoft 365 certified": ["microsoft 365 certified"],
}
CERTIFICATION_ALIASES.update({
    "ccnp": ["ccnp", "cisco certified network professional"],
    "ccna": ["ccna", "cisco certified network associate"],
    "rhce": ["rhce", "red hat certified engineer"],
    "aws solutions architect": ["aws solutions architect", "aws certified solutions architect"],
    "aws cloud practitioner": ["aws cloud practitioner", "aws certified cloud practitioner"],
    "az-900": ["az-900", "azure fundamentals", "microsoft certified azure fundamentals"],
    "az-104": ["az-104", "azure administrator associate", "microsoft certified azure administrator associate"],
    "itil": ["itil", "itil foundation"],
    "prince2": ["prince2", "prince 2"], "cfa": ["cfa", "chartered financial analyst"],
    "acca": ["acca", "association of chartered certified accountants"],
    "cpa": ["cpa", "certified public accountant"], "cma": ["cma", "certified management accountant"],
    "nebosh": ["nebosh"], "iosh": ["iosh"], "osha": ["osha"],
})


def _pattern(alias: str) -> re.Pattern:
    escaped = re.escape(alias.strip())
    # Permit flexible whitespace and common separators without substring matches.
    escaped = escaped.replace(r"\ ", r"\s+")
    return re.compile(r"(?<![\w+#])" + escaped + r"(?![\w+#])", re.I)

def _build_combined(vocabulary):
    alias_to_canonical = {}
    aliases = []
    for canonical, names in vocabulary.items():
        for alias in names:
            key = re.sub(r"\s+", " ", alias.strip().casefold())
            alias_to_canonical.setdefault(key, canonical)
            aliases.append(alias.strip())
    # One regex scan per text instead of testing every alias separately.
    aliases = sorted(set(aliases), key=len, reverse=True)
    alternatives = []
    for alias in aliases:
        escaped = re.escape(alias).replace(r"\ ", r"\s+")
        alternatives.append(escaped)
    combined = re.compile(r"(?<![\w+#])(?:" + "|".join(alternatives) + r")(?![\w+#])", re.I)
    return combined, alias_to_canonical

_SKILL_PATTERN, _SKILL_ALIAS_MAP = _build_combined(SKILL_ALIASES)
_CERT_PATTERN, _CERT_ALIAS_MAP = _build_combined(CERTIFICATION_ALIASES)


def extract_terms(text: str, vocabulary: Dict[str, List[str]] = SKILL_ALIASES) -> List[str]:
    value = str(text or "")
    if vocabulary is SKILL_ALIASES:
        pattern, alias_map = _SKILL_PATTERN, _SKILL_ALIAS_MAP
    elif vocabulary is CERTIFICATION_ALIASES:
        pattern, alias_map = _CERT_PATTERN, _CERT_ALIAS_MAP
    else:
        pattern, alias_map = _build_combined(vocabulary)
    found = set()
    for match in pattern.finditer(value):
        alias = re.sub(r"\s+", " ", match.group(0).strip().casefold())
        canonical = alias_map.get(alias)
        if canonical:
            found.add(canonical)
    if "html and css" in found:
        found.discard("html")
        found.discard("css")
    return sorted(found, key=str.casefold)

def extract_skills(text: str) -> List[str]:
    return extract_terms(text, SKILL_ALIASES)


def extract_certifications(text: str) -> List[str]:
    return extract_terms(text, CERTIFICATION_ALIASES)


def categorize_skills(skills: Iterable[str]) -> List[dict]:
    groups = {
        "Design & Product": {"figma", "ui/ux design", "interaction design", "graphic design", "mobile application design", "web design", "prototyping", "design systems", "usability testing", "ui/ux strategies", "adobe photoshop", "adobe illustrator", "adobe xd", "sketch", "wireframing", "user research", "visual design"},
        "Programming & Software": {"python", "java", "javascript", "typescript", "c", "c++", "c#", ".net", "php", "laravel", "django", "flask", "react", "angular", "vue.js", "node.js", "html", "css", "html and css", "rest api", "graphql", "git", "software testing", "selenium", "agile", "scrum", "microservices"},
        "Data & AI": {"sql", "mysql", "postgresql", "oracle database", "mongodb", "database management", "data analysis", "data visualization", "power bi", "tableau", "microsoft excel", "machine learning", "deep learning", "natural language processing", "artificial intelligence", "tensorflow", "pytorch", "pandas", "numpy"},
        "Network, Cloud & Security": {"networking", "network administration", "routing", "switching", "cisco", "mikrotik", "firewall", "network security", "cybersecurity", "penetration testing", "vulnerability assessment", "siem", "linux", "ubuntu", "red hat enterprise linux", "windows server", "active directory", "system administration", "technical support", "troubleshooting", "virtualization", "vmware", "virtualbox", "docker", "kubernetes", "aws", "microsoft azure", "microsoft 365", "powershell", "bash scripting"},
        "Engineering & CAD": {"autocad", "solidworks", "matlab", "simulink", "proteus", "ni multisim", "ltspice", "orcad", "altium designer", "vivado", "quartus", "arduino", "stm32cubeide", "keil uvision", "electrical engineering", "electronics", "circuit design", "plc programming"},
        "Business & Operations": {"accounting", "financial analysis", "financial reporting", "budgeting", "auditing", "sales", "marketing", "digital marketing", "seo", "content writing", "customer service", "project management", "human resource management", "supply chain management", "inventory management", "business analysis", "communication", "teamwork", "leadership", "problem solving", "procurement", "vendor management", "logistics", "import export documentation", "customs clearance", "vat", "taxation", "payroll", "bookkeeping", "financial accounting", "quickbooks", "tally", "sap", "erp", "office administration", "records management"},
        "Construction & Manufacturing": {"revit", "etabs", "staad pro", "sketchup", "quantity surveying", "boq preparation", "construction management", "structural design", "site supervision", "quality control", "production planning", "garment merchandising", "occupational health and safety"},
        "Education & Healthcare": {"teaching", "curriculum development", "lesson planning", "classroom management", "student counseling", "academic administration", "research methodology", "patient care", "clinical assessment", "nursing", "phlebotomy", "laboratory testing", "medical records", "infection control", "pharmacology", "first aid"},
        "Office & Productivity": {"microsoft word", "microsoft powerpoint", "microsoft outlook", "microsoft teams", "sharepoint"},
    }
    out=[]
    for skill in skills:
        category=next((name for name, members in groups.items() if skill in members), "Other")
        out.append({"skill": skill, "category": category})
    return out
