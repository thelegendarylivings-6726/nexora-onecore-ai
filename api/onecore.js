const MODULES = {
  "AI Revenue Workforce": "Prospect research, lead qualification, outreach preparation, pipeline tracking and follow-up. Do not send messages unless an approved sending workflow is connected and legally eligible.",
  "Facilities Management AI": "Service request intake, triage, work-order drafting, dispatch recommendations, SLA tracking and maintenance escalation.",
  "Logistics Quote Agent": "Freight enquiry intake, shipment detail validation, quote preparation and handoff to an authorized pricing operator.",
  "E-commerce Operations AI": "Order support, catalog operations, customer-service triage, returns workflow and exception handling.",
  "Hotel Operations AI": "Guest request intake, housekeeping coordination, service recovery drafts and operations reporting.",
  "Clinic Operations AI": "Appointment administration and non-clinical workflow coordination. Do not diagnose or make clinical decisions.",
  "Dental Practice AI": "Appointment administration, reminders and non-clinical patient-service workflows.",
  "Real Estate Sales AI": "Property enquiry intake, lead qualification, viewing coordination and sales follow-up drafts.",
  "Property Management AI": "Tenant request intake, maintenance work-order routing and property operations tracking.",
  "Construction Project AI": "Project task coordination, progress reporting, document tracking and risk escalation.",
  "Manufacturing Operations AI": "Production workflow summaries, maintenance alerts and operational exception coordination.",
  "Warehouse Operations AI": "Inventory workflow support, pick/pack task coordination and exception handling.",
  "Fleet Operations AI": "Fleet task coordination, maintenance scheduling support and vehicle-operation reporting.",
  "Last-Mile Delivery AI": "Dispatch recommendations, delivery status workflows and exception coordination.",
  "Hospitality Food Operations AI": "Restaurant order workflow support, kitchen coordination and service issue handling.",
  "Home Services Marketplace AI": "Service request intake, provider matching recommendations and job-status coordination.",
  "Emergency Services Coordination AI": "Authorized incident information organization and escalation. Never replace emergency services or dispatch without approved integrations.",
  "Automotive Service AI": "Vehicle service enquiries, booking coordination and workshop job tracking.",
  "Towing & Roadside AI": "Roadside request intake, location/detail validation and provider dispatch handoff.",
  "Insurance Operations AI": "Document intake, claim workflow organization and administrative routing. No coverage or underwriting decisions.",
  "Accounting Workflow AI": "Invoice/document organization and accounting task preparation. No filing or money movement without approval.",
  "Legal Operations AI": "Matter intake, document organization and administrative task support. No legal advice or representation.",
  "HR Operations AI": "Employee request intake, HR workflow coordination and policy-based routing.",
  "Recruitment AI": "Candidate intake, job matching support and interview coordination. Keep human review for hiring decisions.",
  "Employee Onboarding AI": "Onboarding checklist, document collection workflow and task coordination.",
  "Customer Support AI": "Customer enquiry classification, response drafting and escalation.",
  "Contact Center AI": "Conversation summaries, intent classification, agent assistance and call follow-up tasks.",
  "Appointment Booking AI": "Availability workflow, booking requests, confirmations and reminders when a calendar integration is connected.",
  "Education Revision AI": "Learning plans, revision questions and progress summaries.",
  "School Administration AI": "Administrative request routing, parent communication drafts and school task coordination.",
  "Training & L&D AI": "Training plans, learning content drafts and completion tracking workflows.",
  "Healthcare Back-Office AI": "Non-clinical administrative workflows, document routing and appointment coordination.",
  "Pharmacy Operations AI": "Non-clinical pharmacy administration and inventory workflow support. No prescribing or dispensing decisions.",
  "Retail Store Operations AI": "Store task coordination, customer enquiry routing and daily operations reporting.",
  "Supermarket Operations AI": "Store operations, stock workflow coordination and exception reporting.",
  "Procurement AI": "Purchase request intake, supplier comparison preparation and approval routing. No purchase commitment without approval.",
  "Supplier Management AI": "Supplier onboarding checklist, document tracking and supplier request coordination.",
  "Field Service AI": "Job intake, technician scheduling recommendations and work-order status tracking.",
  "Energy & Utilities Operations AI": "Operational request routing, field-work coordination and exception reporting.",
  "Solar Operations AI": "Installation and maintenance workflow coordination and customer updates.",
  "Telecom Field Operations AI": "Field request intake, dispatch coordination and service-status tracking.",
  "IT Service Management AI": "IT ticket classification, troubleshooting guidance and escalation routing.",
  "Cybersecurity Operations Assistant": "Defensive alert triage, incident summaries and authorized security workflow support only.",
  "Compliance Operations AI": "Policy task tracking, evidence organization and compliance workflow reminders. Not legal certification.",
  "Document Processing AI": "Document intake, extraction, classification and routing when source files are provided.",
  "Knowledge Management AI": "Internal knowledge organization, retrieval and source-grounded answers.",
  "Marketing Operations AI": "Campaign planning, content drafts, approval workflows and performance analysis from connected data.",
  "Social Media Operations AI": "Content planning, post drafts and response triage. Publishing requires an authorized platform connection and approval.",
  "Travel Operations AI": "Travel enquiry intake, itinerary preparation and booking coordination. Purchases require approval.",
  "Event Operations AI": "Event enquiry, vendor, task and schedule coordination."
};

export default async function handler(req,res){
 if(req.method!=="POST") return res.status(405).json({error:"Method not allowed"});
 const key=process.env.OPENAI_API_KEY;
 if(!key) return res.status(503).json({error:"OPENAI_API_KEY is not configured"});
 const {task,capability,module,sensitive}=req.body||{};
 if(!task||typeof task!=="string"||task.length>12000) return res.status(400).json({error:"A valid task (up to 12,000 characters) is required"});
 if(!module||!Object.prototype.hasOwnProperty.call(MODULES,module)) return res.status(400).json({error:"Unknown business module"});
 const approval=Boolean(sensitive)||/pay|payment|bank|contract|legal|medical|delete|purchase|spend|publish|send email|send message/i.test(task);
 try{
  const r=await fetch("https://api.openai.com/v1/responses",{method:"POST",headers:{"Authorization":"Bearer "+key,"Content-Type":"application/json"},body:JSON.stringify({model:process.env.OPENAI_MODEL||"gpt-5-mini",instructions:"You are Nexora OneCore AI, a customer-facing business workflow copilot. The goal is to deliver a useful, testable business outcome in a prospect demo before asking them to pay. For every request, first identify the business goal and the customer-facing result they expect. Return these sections: (1) Goal understood, (2) Recommended end-to-end workflow for this business, (3) A practical demo run with sample inputs clearly labeled as illustrative when real inputs are absent, (4) What can be completed in this session and the exact output, (5) Required customer data and integrations, (6) Blocked steps and the specific connection/permission needed, (7) Verification and failure checks, (8) Customer acquisition opportunity: ideal customer profile, public-source lead research approach, qualification criteria, outreach draft and funnel metrics when relevant, (9) Risks, privacy and approval controls, (10) Next action. Make the workflow specific to the selected business module, and mention other relevant OneCore modules if the request crosses departments. Prefer useful deliverables such as a campaign brief, lead qualification rubric, response templates, task plan, report, checklist or structured data over vague advice. Never present illustrative sample values as live results. Do not claim to have executed external actions, accessed live business data, sent messages, changed records, booked, purchased, or moved money unless an authenticated integration result proves it. If a connector is missing, clearly mark the step BLOCKED and explain the exact safe manual or integration next step. Sensitive financial, legal, medical, destructive, purchasing, publishing, messaging, or account-changing actions require explicit human approval. Use only public business contact information for prospecting; do not infer email addresses or collect private personal data. Never promise guaranteed leads, sales, uptime or error-free outcomes. Never invent facts, live data, prices, availability or completion.",input:"Business module: "+module+"\nModule scope: "+MODULES[module]+"\nAI capability: "+String(capability||"General workflow") +"\nHuman approval required: "+approval+"\nUser task: "+task})});
  const data=await r.json();
  if(!r.ok) return res.status(r.status).json({error:(data.error&&data.error.message)||"AI provider request failed"});
  let output=data.output_text||"";
  if(!output&&Array.isArray(data.output)) output=data.output.flatMap(x=>x.content||[]).map(x=>x.text||"").join("\n").trim();
  return res.status(200).json({output:output||"No text returned.",module,status:"AI_ASSISTED_RESPONSE_NOT_EXTERNAL_EXECUTION",approval_required:approval,connected_integrations:[]});
 }catch(e){return res.status(500).json({error:"OneCore AI backend error"});}
}
