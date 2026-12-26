# Old template style (navy headings, rules, footer), tailored RF content, no numericals
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Table, TableStyle, HRFlowable
NAVY=colors.HexColor("#1a365d"); GREY=colors.HexColor("#444444")
S={"name":ParagraphStyle("name",fontName="Helvetica-Bold",fontSize=20,leading=23,alignment=TA_CENTER,textColor=NAVY,spaceAfter=2),
"tag":ParagraphStyle("tag",fontName="Helvetica-Bold",fontSize=9.5,leading=12,alignment=TA_CENTER,textColor=GREY,spaceAfter=2),
"contact":ParagraphStyle("contact",fontName="Helvetica",fontSize=8.8,leading=11.5,alignment=TA_CENTER,textColor=GREY),
"h":ParagraphStyle("h",fontName="Helvetica-Bold",fontSize=11.5,leading=14,textColor=NAVY,spaceBefore=8,spaceAfter=3,keepWithNext=1),
"body":ParagraphStyle("body",fontName="Helvetica",fontSize=9.2,leading=11.9,alignment=TA_JUSTIFY,spaceAfter=3),
"bullet":ParagraphStyle("bullet",fontName="Helvetica",fontSize=9.2,leading=11.9,alignment=TA_JUSTIFY,leftIndent=11,bulletIndent=2,spaceAfter=3.5),
"skill_l":ParagraphStyle("skill_l",fontName="Helvetica-Bold",fontSize=9.0,leading=11.5),
"skill_r":ParagraphStyle("skill_r",fontName="Helvetica",fontSize=9.0,leading=11.5)}
def footer(c,d):
    c.saveState(); c.setFont("Helvetica",7.5); c.setFillColor(GREY)
    c.drawCentredString(A4[0]/2,13*mm,"Kiran Kumar Bandi  |  Taoyuan, Taiwan  |  kirankumar20030312@gmail.com  |  +886 090 848 3555"); c.restoreState()
def heading(t): return [Paragraph(t,S["h"]),HRFlowable(width="100%",thickness=0.7,color=NAVY,spaceAfter=5)]
def bullet(t): return Paragraph(t,S["bullet"],bulletText="\u2022")
doc=BaseDocTemplate("/home/hatch/workspace/your_files/Kiran_Sercomm_Pegatron_RF_Resume.pdf",pagesize=A4,leftMargin=16*mm,rightMargin=16*mm,topMargin=13*mm,bottomMargin=16*mm,title="Resume - Kiran Kumar Bandi",author="Kiran Kumar Bandi")
frame=Frame(doc.leftMargin,doc.bottomMargin,doc.width,doc.height,id="main")
doc.addPageTemplates([PageTemplate(id="page",frames=[frame],onPage=footer)])
st=[Paragraph("KIRAN KUMAR BANDI",S["name"]),
Paragraph("Wireless Communications / Antenna / RF | Software &amp; Data Engineer",S["tag"]),
Paragraph("Currently: Taoyuan, Taiwan<br/>Phone: +886 090 848 3555 &nbsp; Email: kirankumar20030312@gmail.com<br/>LinkedIn: linkedin.com/in/bandi-kiran-03122924",S["contact"])]
st+=heading("Profile")
st.append(Paragraph("Master's student at Yuan Ze University, Taiwan, with strong academic record and published wireless research. Hands-on antenna simulation in Ansys HFSS with Python automation, plus software, data and industrial AI experience. Taiwan work permit, available immediately.",S["body"]))
st+=heading("Core Technical Skills")
skills=[("Antenna / RF","Ansys HFSS, MATLAB Antenna Toolbox, S11/VSWR, bandwidth, efficiency, radiation pattern, impedance matching, slot/patch design, cavity and keep-out design, PCB/hand detuning checks, PyAEDT automation."),
("Wireless &amp; IoT","2.4 GHz/Bluetooth, Wi-Fi and cellular basics, federated DRL, channel estimation, MQTT, edge-cloud, real-time monitoring."),
("AI &amp; Computer Vision","PyTorch, TensorFlow, YOLOv8, OpenCV, edge deployment (Jetson), ONNX, TensorRT."),
("Software / Data","Python, C/C++, Django, Flask, REST APIs, Docker, Git, Linux, SQL, Pandas, Scikit-learn, ETL pipelines."),
("Language","English (fluent), Mandarin Chinese (basic), Telugu (native).")]
t=Table([[Paragraph(a,S["skill_l"]),Paragraph(b,S["skill_r"])] for a,b in skills],colWidths=[38*mm,doc.width-38*mm])
t.setStyle(TableStyle([("VALIGN",(0,0),(-1,-1),"TOP"),("LEFTPADDING",(0,0),(-1,-1),0),("RIGHTPADDING",(0,0),(-1,-1),4),("TOPPADDING",(0,0),(-1,-1),1.6),("BOTTOMPADDING",(0,0),(-1,-1),1.6)]))
st.append(t)
st+=heading("Key Projects")
for b in ["<b>Antenna Design &amp; Feasibility Tool</b> — HFSS slot/patch simulation with batch parametric sweeps, matching, efficiency and pattern analysis; AI tool combining physics checks and surrogate models to judge feasibility before simulation.",
"<b>ML-Based Signal Quality Prediction</b> — Wireless signal quality and anomaly prediction from data.",
"<b>AOI Defect Detection Pipeline</b> — Real-time inspection on edge hardware, PyTorch/OpenCV/MQTT/Docker.",
"<b>Real-Time IoT Monitoring Dashboard</b> — Live MQTT sensor streams, Django backend, Grafana visualisation.",
"<b>Data Analytics &amp; NLP Pipeline</b> — BERT-based analysis on structured data streams, Pandas/SQL.",
"<b>Edge-AI Image Classification</b> — CNN deployment on Raspberry Pi and Jetson Nano.",
"<b>Aircraft Cockpit Systems V&amp;V</b> — Requirements decomposition, interface analysis, V-model verification."]:
    st.append(bullet(b))
st+=heading("Experience")
for b in ["<b>App Development Intern, Hive Capital Agency</b> — Logistics application development, Oct-Dec 2026.",
"<b>Part-time, Shopee Logistics, Taiwan</b> — Warehouse operations and spreadsheet allowance/overtime verification."]:
    st.append(bullet(b))
st+=heading("Research Publications")
for b in ["<b>Energy-Aware Federated DRL with Adaptive Differential Privacy for SAGIN Vehicular Networks</b> — ICC Workshops 2026, published.",
"<b>Budget-Aware DP Federated Multi-Agent DRL for eROAD WPT-Assisted Vehicular Edge Computing</b> — IEEE GLOBECOM 2026 Workshops, presented; publication pending."]:
    st.append(bullet(b))
st+=heading("Education")
for b in ["<b>Yuan Ze University, Taoyuan</b> — Master's, wireless communications research, 2025-2027. 96% overall (2 semesters), 97.8% Semester 1, top of cohort. Expected graduation June-July 2027.",
"<b>Tamkang University, Taiwan</b> — International exchange, Sep 2024-Jul 2025.",
"<b>Kalasalingam Academy, India</b> — B.Tech, Computer Science &amp; Engineering (AI &amp; ML), 2021-2025. GPA 9.20/10."]:
    st.append(bullet(b))
st+=heading("Awards")
st.append(bullet("IBM ICE Day Project Expo 1st; IIT Madras Hackathon 2nd, wireless mesh prototype; BJP Startup Innovation Challenge top position."))
doc.build(st); print("built")
