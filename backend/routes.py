from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from career_data import CAREER_FALLBACK, career_map
from career_logic import recommend_career_from_interests
from chatbot import generate_chat_response
from database import get_db
from models import Bookmark, Career, CareerSearch, ContactMessage, Degree, QuizResult, Report, User
from schemas import (
    CareerQuiz,
    CareerRequest,
    ChatRequest,
    ContactCreate,
    DashboardRequest,
    DegreeRequest,
    InterestInput,
    PasswordChange,
    ProfileUpdate,
    ReportRequest,
    StreamRequest,
    UserCreate,
    UserLogin,
)
from security import (
    create_access_token,
    get_current_user,
    get_optional_user,
    hash_password,
    verify_password,
)

router = APIRouter()

# -----------------------------------------------------------------------------
# Local catalog data used by career recommendation, stream selector & degrees
# -----------------------------------------------------------------------------
CAREER_CATALOG = {
    "mathematics": [
        {
            "title": "Data Scientist",
            "description": "Analyse large datasets to find insights using Python, statistics, and machine learning.",
            "skills": ["Python", "Statistics", "ML"],
            "entrance_exams": ["JEE Main", "CUET"],
        },
        {
            "title": "Actuary",
            "description": "Use maths and statistics to assess financial risks in insurance and finance sectors.",
            "skills": ["Statistics", "Risk Analysis", "Excel"],
            "entrance_exams": ["IAI Actuarial Exams"],
        },
        {
            "title": "Financial Analyst",
            "description": "Evaluate financial data to guide business investment decisions and corporate strategy.",
            "skills": ["Accounting", "Finance", "Excel"],
            "entrance_exams": ["CFA", "CA Foundation"],
        },
        {
            "title": "Software Engineer",
            "description": "Design, build and maintain software applications across web, mobile and enterprise.",
            "skills": ["Programming", "DSA", "Problem Solving"],
            "entrance_exams": ["JEE Main", "BITSAT"],
        },
    ],
    "science": [
        {
            "title": "Medical Doctor (MBBS)",
            "description": "Diagnose and treat patients; specialise in surgery, medicine or other healthcare fields.",
            "skills": ["Biology", "Chemistry", "Patient Care"],
            "entrance_exams": ["NEET UG"],
        },
        {
            "title": "Research Scientist",
            "description": "Conduct experiments to advance knowledge in physics, chemistry, or biology.",
            "skills": ["Research", "Lab Work", "Analysis"],
            "entrance_exams": ["CUET", "IIT JAM"],
        },
        {
            "title": "Biomedical Engineer",
            "description": "Combine engineering and medicine to design healthcare devices and equipment.",
            "skills": ["Engineering", "Biology", "Electronics"],
            "entrance_exams": ["JEE Main", "NEET"],
        },
        {
            "title": "Pharmacist",
            "description": "Dispense medications and counsel patients on safe pharmaceutical use.",
            "skills": ["Chemistry", "Biology", "Healthcare"],
            "entrance_exams": ["GPAT", "NEET"],
        },
    ],
    "commerce": [
        {
            "title": "Chartered Accountant",
            "description": "Manage financial accounts, audit firms, and provide expert tax and financial advice.",
            "skills": ["Accounting", "Taxation", "Finance"],
            "entrance_exams": ["CA Foundation", "CUET"],
        },
        {
            "title": "Business Analyst",
            "description": "Bridge IT and business by identifying needs and recommending data-driven solutions.",
            "skills": ["Analysis", "Communication", "Excel"],
            "entrance_exams": ["CAT", "CUET"],
        },
        {
            "title": "Investment Banker",
            "description": "Help companies raise capital, manage mergers, and advise on financial transactions.",
            "skills": ["Finance", "Valuation", "Excel"],
            "entrance_exams": ["CAT", "GMAT"],
        },
        {
            "title": "Marketing Manager",
            "description": "Plan and execute campaigns to promote products and grow brand awareness.",
            "skills": ["Marketing", "Creativity", "Analytics"],
            "entrance_exams": ["CAT", "XAT"],
        },
    ],
    "arts": [
        {
            "title": "Journalist",
            "description": "Research and report news stories across print, digital, radio, or television media.",
            "skills": ["Writing", "Communication", "Research"],
            "entrance_exams": ["CUET", "IIMC Entrance"],
        },
        {
            "title": "Psychologist",
            "description": "Study human behaviour and mental processes to help people overcome emotional challenges.",
            "skills": ["Empathy", "Counseling", "Analysis"],
            "entrance_exams": ["CUET", "University Exams"],
        },
        {
            "title": "Graphic Designer",
            "description": "Create visual content for brands, websites, advertisements, and digital platforms.",
            "skills": ["Creativity", "Photoshop", "Illustration"],
            "entrance_exams": ["NID DAT", "NIFT"],
        },
        {
            "title": "Social Worker",
            "description": "Support individuals and communities to improve social functioning and well-being.",
            "skills": ["Empathy", "Communication", "Counseling"],
            "entrance_exams": ["CUET", "University Exams"],
        },
    ],
    "technology": [
        {
            "title": "AI / ML Engineer",
            "description": "Build artificial intelligence and machine learning systems for modern applications.",
            "skills": ["Python", "TensorFlow", "Maths"],
            "entrance_exams": ["JEE Main", "BITSAT"],
        },
        {
            "title": "Cybersecurity Analyst",
            "description": "Protect computer systems and networks from cyber attacks and data breaches.",
            "skills": ["Networking", "Ethical Hacking", "Security"],
            "entrance_exams": ["JEE Main", "CUET"],
        },
        {
            "title": "Web Developer",
            "description": "Design and build websites and web applications for businesses and individuals.",
            "skills": ["HTML", "CSS", "JavaScript"],
            "entrance_exams": ["JEE Main", "CUET"],
        },
        {
            "title": "Cloud Architect",
            "description": "Design and manage cloud computing infrastructure for organisations.",
            "skills": ["AWS", "DevOps", "Networking"],
            "entrance_exams": ["JEE Main", "GATE"],
        },
    ],
    "biology": [
        {
            "title": "Doctor (MBBS)",
            "description": "Diagnose illnesses, prescribe treatments, and care for patients in hospitals.",
            "skills": ["Medicine", "Biology", "Patient Care"],
            "entrance_exams": ["NEET UG"],
        },
        {
            "title": "Biologist / Researcher",
            "description": "Study living organisms and their environment through scientific research.",
            "skills": ["Lab Skills", "Research", "Analysis"],
            "entrance_exams": ["CUET", "IIT JAM"],
        },
        {
            "title": "Dietitian",
            "description": "Advise individuals on healthy eating and nutrition to improve health outcomes.",
            "skills": ["Nutrition", "Biology", "Counseling"],
            "entrance_exams": ["CUET", "University Exams"],
        },
        {
            "title": "Dentist (BDS)",
            "description": "Diagnose and treat dental problems and promote oral health care.",
            "skills": ["Biology", "Surgery", "Patient Care"],
            "entrance_exams": ["NEET UG"],
        },
    ],
}

STREAM_CATALOG = {
    "Science": {
        "stream": "Science",
        "description": "Best for analytical minds. Opens doors to engineering, medicine, technology, and research.",
        "subjects": ["Physics", "Chemistry", "Mathematics", "Biology", "Computer Science"],
        "career_opportunities": ["AI Engineer", "Machine Learning Engineer", "Data Scientist", "Software Developer", "Doctor"],
    },
    "Commerce": {
        "stream": "Commerce",
        "description": "Ideal for business-minded individuals. Leads to finance, accounting, and management.",
        "subjects": ["Accountancy", "Business Studies", "Economics", "Mathematics", "Entrepreneurship"],
        "career_opportunities": ["Chartered Accountant", "Investment Banker", "Financial Analyst", "Business Analyst"],
    },
    "Arts": {
        "stream": "Arts",
        "description": "Best for creative minds. Opens paths in humanities, social sciences, law, and creative fields.",
        "subjects": ["History", "Political Science", "Psychology", "Sociology", "Literature"],
        "career_opportunities": ["Graphic Designer", "Journalist", "Content Writer", "Psychologist", "Lawyer"],
    },
}

DEGREE_CATALOG = [
    {
        "name": "B.Tech (Computer Science)",
        "stream": "Science",
        "description": "Bachelor of Technology in Computer Science — software development, algorithms, and computing systems.",
        "duration": "4 Years",
        "fee_range": "₹4–15 Lakhs",
        "entrance_exams": ["JEE Main", "JEE Advanced", "BITSAT"],
    },
    {
        "name": "MBBS",
        "stream": "Science",
        "description": "Bachelor of Medicine and Surgery — primary medical degree for becoming a doctor.",
        "duration": "5.5 Years",
        "fee_range": "₹5–80 Lakhs",
        "entrance_exams": ["NEET UG"],
    },
    {
        "name": "B.Com (Hons)",
        "stream": "Commerce",
        "description": "Bachelor of Commerce — in-depth knowledge of accounting, finance, and business.",
        "duration": "3 Years",
        "fee_range": "₹1–5 Lakhs",
        "entrance_exams": ["CUET", "University Exams"],
    },
    {
        "name": "BBA",
        "stream": "Commerce",
        "description": "Bachelor of Business Administration — prepares students for management and entrepreneurship.",
        "duration": "3 Years",
        "fee_range": "₹2–10 Lakhs",
        "entrance_exams": ["CUET", "IPMAT"],
    },
    {
        "name": "B.Sc. (Physics)",
        "stream": "Science",
        "description": "Bachelor of Science in Physics — fundamental principles of matter, energy, and the universe.",
        "duration": "3 Years",
        "fee_range": "₹1–4 Lakhs",
        "entrance_exams": ["CUET", "University Exams"],
    },
    {
        "name": "B.A. (Psychology)",
        "stream": "Arts",
        "description": "Bachelor of Arts in Psychology — human behavior, mental processes, and therapy.",
        "duration": "3 Years",
        "fee_range": "₹1–5 Lakhs",
        "entrance_exams": ["CUET", "University Exams"],
    },
    {
        "name": "LLB",
        "stream": "Arts",
        "description": "Bachelor of Laws — professional degree required to practice law in India.",
        "duration": "3 Years",
        "fee_range": "₹2–8 Lakhs",
        "entrance_exams": ["CLAT", "AILET"],
    },
    {
        "name": "B.Arch",
        "stream": "Science",
        "description": "Bachelor of Architecture — building design, urban planning, and architectural theory.",
        "duration": "5 Years",
        "fee_range": "₹3–12 Lakhs",
        "entrance_exams": ["NATA", "JEE Main Paper 2"],
    },
    {
        "name": "BCA",
        "stream": "Science",
        "description": "Bachelor of Computer Applications — programming, software development, and IT solutions.",
        "duration": "3 Years",
        "fee_range": "₹1–5 Lakhs",
        "entrance_exams": ["CUET", "University Exams"],
    },
    {
        "name": "B.Sc. (Nursing)",
        "stream": "Science",
        "description": "Bachelor of Science in Nursing — professional nursing and patient care.",
        "duration": "4 Years",
        "fee_range": "₹2–8 Lakhs",
        "entrance_exams": ["NEET", "State Nursing Entrance"],
    },
    {
        "name": "B.Des (Design)",
        "stream": "Arts",
        "description": "Bachelor of Design — UI/UX, product design, fashion, and visual communication.",
        "duration": "4 Years",
        "fee_range": "₹3–15 Lakhs",
        "entrance_exams": ["NID DAT", "NIFT", "CEED"],
    },
    {
        "name": "B.Pharm",
        "stream": "Science",
        "description": "Bachelor of Pharmacy — pharmaceutical sciences and drug development.",
        "duration": "4 Years",
        "fee_range": "₹2–8 Lakhs",
        "entrance_exams": ["GPAT", "NEET"],
    },
    {
        "name": "B.A. (Journalism & Mass Communication)",
        "stream": "Arts",
        "description": "Prepares students for careers in print, digital, television journalism, and PR.",
        "duration": "3 Years",
        "fee_range": "₹1–6 Lakhs",
        "entrance_exams": ["CUET", "IIMC Entrance"],
    },
    {
        "name": "B.Sc. (Data Science & AI)",
        "stream": "Science",
        "description": "Focuses on statistics, machine learning, Python, and data engineering.",
        "duration": "3 Years",
        "fee_range": "₹2–8 Lakhs",
        "entrance_exams": ["CUET", "University Exams"],
    },
]


def _score_stream_answers(answers: list[int]) -> tuple[str, int]:
    s = c = a = 0
    for i, v in enumerate(answers):
        if i == 0:
            if v in (0, 2):
                s += 1
            elif v == 1:
                c += 1
            else:
                a += 1
        elif i == 1:
            if v in (0, 2):
                s += 1
            elif v == 1:
                c += 1
            else:
                a += 1
        elif i == 2:
            if v in (0, 1):
                s += 1
            elif v == 2:
                c += 1
            else:
                a += 1
        elif i == 3:
            if v == 0:
                s += 1
            elif v == 2:
                c += 1
            else:
                a += 1
        elif i == 4:
            if v == 1:
                s += 1
            elif v == 2:
                c += 1
            elif v == 3:
                a += 1
    total = max(s + c + a, 1)
    if c >= s and c >= a:
        return "Commerce", min(96, 60 + round((c / total) * 35))
    if a > s and a > c:
        return "Arts", min(96, 60 + round((a / total) * 35))
    return "Science", min(96, 60 + round((s / total) * 35))


def _match_career_catalog(subjects: str | None, interests: str | None) -> list[dict]:
    key = f"{subjects or ''} {interests or ''}".lower()
    if "math" in key:
        return CAREER_CATALOG["mathematics"]
    if "bio" in key or "medic" in key or "doctor" in key:
        return CAREER_CATALOG["biology"]
    if any(k in key for k in ("tech", "computer", "coding", "ai", "software", " it")):
        return CAREER_CATALOG["technology"]
    if any(k in key for k in ("commerce", "account", "business", "finance", "econ")):
        return CAREER_CATALOG["commerce"]
    if any(k in key for k in ("art", "history", "english", "literature", "psych", "design", "geo", "politic")):
        return CAREER_CATALOG["arts"]
    if any(k in key for k in ("science", "physics", "chem")):
        return CAREER_CATALOG["science"]
    return [
        CAREER_CATALOG["mathematics"][0],
        CAREER_CATALOG["science"][0],
        CAREER_CATALOG["technology"][0],
        CAREER_CATALOG["commerce"][0],
    ]


# -----------------------------------------------------------------------------
# AUTHENTICATION & PROFILE
# -----------------------------------------------------------------------------
@router.post("/register", status_code=status.HTTP_201_CREATED)
def register_user(user: UserCreate, db: Session = Depends(get_db)):
    clean_name = user.name.strip()
    if not clean_name:
        raise HTTPException(status_code=400, detail="Name is required")
    if len(user.password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    clean_email = user.email.lower()
    existing_user = db.query(User).filter(User.email == clean_email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    new_user = User(
        name=clean_name,
        email=clean_email,
        password=hash_password(user.password),
        stream=user.stream,
        interests=user.interests,
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return {"message": "User registered successfully"}


@router.post("/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):
    clean_email = user.email.lower()
    db_user = db.query(User).filter(User.email == clean_email).first()

    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")

    if not verify_password(user.password, db_user.password):
        raise HTTPException(status_code=401, detail="Invalid password")

    access_token = create_access_token(db_user.id, db_user.email)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user.id,
            "name": db_user.name,
            "email": db_user.email,
            "stream": db_user.stream,
            "interests": db_user.interests,
            "created_at": db_user.created_at.isoformat() if db_user.created_at else None,
        },
    }


@router.put("/profile")
def update_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if data.name is not None and data.name.strip():
        current_user.name = data.name.strip()
    if data.stream is not None:
        current_user.stream = data.stream.strip() or None
    if data.interests is not None:
        current_user.interests = data.interests.strip() or None
    current_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(current_user)
    return {
        "message": "Profile updated successfully",
        "user": {
            "id": current_user.id,
            "name": current_user.name,
            "email": current_user.email,
            "stream": current_user.stream,
            "interests": current_user.interests,
            "created_at": current_user.created_at.isoformat() if current_user.created_at else None,
        },
    }


@router.post("/change-password")
def change_password(
    data: PasswordChange,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    if not verify_password(data.current_password, current_user.password):
        raise HTTPException(status_code=400, detail="Current password is incorrect")
    if len(data.new_password) < 6:
        raise HTTPException(status_code=400, detail="New password must be at least 6 characters")
    current_user.password = hash_password(data.new_password)
    current_user.updated_at = datetime.now(timezone.utc)
    db.commit()
    return {"message": "Password updated successfully"}


# -----------------------------------------------------------------------------
# CAREER RECOMMENDATION
# -----------------------------------------------------------------------------
@router.post("/recommend-career")
def recommend_career(
    data: CareerRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    stream = data.stream
    interest = data.interests

    if stream and interest and stream in career_map and interest in career_map[stream]:
        career_info = career_map[stream][interest]
        response = {
            "career": career_info["career"],
            "skills_required": career_info["skills"],
            "roadmap": career_info["roadmap"],
            "careers": [
                {
                    "title": career_info["career"],
                    "description": f"Recommended career path for {stream} students interested in {interest}.",
                    "skills": career_info["skills"],
                    "entrance_exams": [],
                }
            ],
        }
    else:
        matched = _match_career_catalog(data.subjects, data.interests)
        response = {
            "career": matched[0]["title"],
            "skills_required": matched[0]["skills"],
            "careers": matched,
        }

    if current_user is not None:
        search = CareerSearch(
            user_id=current_user.id,
            subject=data.subjects or data.stream or "General",
            career_name=response["career"],
            created_at=datetime.now(timezone.utc),
        )
        db.add(search)
        db.commit()

    return response


# -----------------------------------------------------------------------------
# CAREER QUIZ
# -----------------------------------------------------------------------------
@router.post("/career-quiz")
def career_quiz(data: CareerQuiz):
    if data.likes_programming and data.likes_math:
        return {
            "recommended_career": "AI Engineer",
            "reason": "You enjoy programming and mathematics",
        }
    if data.likes_design:
        return {
            "recommended_career": "UI/UX Designer",
            "reason": "You enjoy designing and creativity",
        }
    return {
        "recommended_career": "Business Analyst",
        "reason": "You may prefer analytical and business roles",
    }


# -----------------------------------------------------------------------------
# CAREER CHATBOT (Multi-answer + context-aware)
# -----------------------------------------------------------------------------
@router.post("/career-chat")
def career_chat(data: ChatRequest):
    return generate_chat_response(data.question, last_topic=data.last_topic)


# -----------------------------------------------------------------------------
# AI CAREER MATCH
# -----------------------------------------------------------------------------
@router.post("/ai-career-recommendation")
def ai_recommend(data: InterestInput):
    career, score = recommend_career_from_interests(data.interests)
    return {
        "recommended_career": career,
        "match_score": score,
    }


# -----------------------------------------------------------------------------
# STREAM SELECTOR
# -----------------------------------------------------------------------------
@router.post("/select-stream")
def select_stream(
    data: StreamRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    confidence = 85
    if data.answers is not None and len(data.answers) > 0:
        stream, confidence = _score_stream_answers(data.answers)
    else:
        stream = data.stream or "Science"

    info = STREAM_CATALOG.get(stream)
    if info is None:
        return {
            "stream": stream,
            "interest": data.interest,
            "recommended_careers": [],
            "career_opportunities": [],
            "subjects": [],
            "confidence": confidence,
        }

    if current_user is not None:
        quiz_result = QuizResult(
            user_id=current_user.id,
            stream=stream,
            confidence=confidence,
            answers=data.answers,
            created_at=datetime.now(timezone.utc),
        )
        db.add(quiz_result)
        db.commit()

    return {
        "stream": info["stream"],
        "interest": data.interest,
        "description": info["description"],
        "subjects": info["subjects"],
        "recommended_careers": info["career_opportunities"],
        "career_opportunities": info["career_opportunities"],
        "confidence": confidence,
    }


# -----------------------------------------------------------------------------
# DEGREE FINDER
# -----------------------------------------------------------------------------
@router.post("/degree-finder")
def degree_finder(data: DegreeRequest, db: Session = Depends(get_db)):
    q = (data.query or data.subject or "").strip().lower()
    stream = (data.stream or "").strip()

    degrees = list(DEGREE_CATALOG)
    if stream:
        stream_l = stream.lower()
        degrees = [d for d in degrees if d["stream"].lower() == stream_l]
    if q:
        degrees = [
            d
            for d in degrees
            if q in d["name"].lower()
            or q in d["description"].lower()
            or q in d["stream"].lower()
            or any(q in e.lower() for e in d["entrance_exams"])
        ]

    # Also include DB degrees that aren't already listed by exact name
    db_degrees = db.query(Degree).join(Career).all()
    existing_names = {d["name"].lower() for d in degrees}
    stream_l = stream.lower() if stream else ""
    for deg in db_degrees:
        if deg.degree_name.lower() in existing_names:
            continue
        career_stream = deg.career.stream if deg.career else ""
        if stream_l and career_stream.lower() != stream_l:
            continue
        if q and q not in deg.degree_name.lower() and q not in career_stream.lower():
            continue
        degrees.append(
            {
                "name": deg.degree_name,
                "stream": career_stream,
                "description": deg.career.description if deg.career else "",
                "duration": deg.duration,
                "fee_range": "Varies by college",
                "entrance_exams": ["CUET", "University Exams"],
            }
        )

    return {
        "stream": stream or None,
        "recommended_degrees": [d["name"] for d in degrees],
        "degrees": degrees,
    }


# -----------------------------------------------------------------------------
# DASHBOARD
# -----------------------------------------------------------------------------
@router.post("/dashboard")
def dashboard(
    data: DashboardRequest,
    db: Session = Depends(get_db),
    current_user: User | None = Depends(get_optional_user),
):
    user = current_user
    if user is None and data.user_id is not None:
        user = db.query(User).filter(User.id == data.user_id).first()
    if user is None and data.email:
        user = db.query(User).filter(User.email == data.email.lower()).first()

    if user is None:
        return {
            "user_email": data.email,
            "stream": "Science",
            "interest": "AI",
            "recommended_career": [
                "AI Engineer",
                "Machine Learning Engineer",
                "Data Scientist",
            ],
            "modules_used": 0,
            "reports_count": 0,
            "career_recommendations": 0,
            "streak": 0,
            "recent_activity": [],
        }

    quizzes = (
        db.query(QuizResult)
        .filter(QuizResult.user_id == user.id)
        .order_by(QuizResult.created_at.desc())
        .all()
    )
    searches = (
        db.query(CareerSearch)
        .filter(CareerSearch.user_id == user.id)
        .order_by(CareerSearch.created_at.desc())
        .all()
    )
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == user.id).all()
    reports_count = db.query(Report).filter(Report.user_id == user.id).count()

    latest_stream = quizzes[0].stream if quizzes else (user.stream or "Science")
    modules_used = int(bool(quizzes)) + int(bool(searches)) + int(bool(bookmarks))
    recommended_careers = STREAM_CATALOG.get(latest_stream, STREAM_CATALOG["Science"])["career_opportunities"]

    activity: list[dict] = []
    for q in quizzes[:3]:
        activity.append(
            {
                "action": f"Completed Stream Selector quiz — recommended {q.stream}",
                "time": q.created_at.strftime("%d %b %Y") if q.created_at else "",
            }
        )
    for s in searches[:3]:
        activity.append(
            {
                "action": f"Explored career: {s.career_name or s.subject}",
                "time": s.created_at.strftime("%d %b %Y") if s.created_at else "",
            }
        )

    return {
        "user_email": user.email,
        "stream": latest_stream,
        "interest": user.interests or "Exploring",
        "recommended_career": recommended_careers,
        "modules_used": modules_used,
        "reports_count": reports_count + (1 if quizzes or searches or bookmarks else 0),
        "career_recommendations": len(searches),
        "streak": 1 if (quizzes or searches or bookmarks) else 0,
        "recent_activity": activity[:5],
    }


# -----------------------------------------------------------------------------
# CONTACT
# -----------------------------------------------------------------------------
@router.post("/contact")
def send_contact_message(data: ContactCreate, db: Session = Depends(get_db)):
    content = f"[{data.subject.strip()}] {data.message.strip()}" if data.subject and data.subject.strip() else data.message.strip()
    message = ContactMessage(
        name=data.name.strip(),
        email=data.email.lower(),
        message=content,
    )
    db.add(message)
    db.commit()
    db.refresh(message)
    return {"message": "Message sent successfully"}


# -----------------------------------------------------------------------------
# REPORTS & BOOKMARKS
# -----------------------------------------------------------------------------
class SaveReportSchema(BaseModel):
    stream: Optional[str] = None
    confidence: Optional[int] = None
    subject: Optional[str] = None
    interests: Optional[str] = None
    skills: Optional[str] = None
    quiz_answers: Optional[List[int]] = None
    grade: Optional[str] = None
    city: Optional[str] = None


class BookmarkSchema(BaseModel):
    degree_name: str
    duration: Optional[str] = None
    fee_range: Optional[str] = None
    entrance_exams: Optional[List[str]] = []


@router.get("/reports")
def get_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        quizzes = (
            db.query(QuizResult)
            .filter(QuizResult.user_id == current_user.id)
            .order_by(QuizResult.created_at.desc())
            .all()
        )
        quiz = quizzes[0] if quizzes else None
        career_searches = (
            db.query(CareerSearch)
            .filter(CareerSearch.user_id == current_user.id)
            .order_by(CareerSearch.created_at.desc())
            .all()
        )
        bookmarks = db.query(Bookmark).filter(Bookmark.user_id == current_user.id).all()
        report = (
            db.query(Report)
            .filter(Report.user_id == current_user.id)
            .order_by(Report.created_at.desc())
            .first()
        )

        stats = {
            "modules_used": len(
                set(
                    [s.subject for s in career_searches if s.subject]
                    + ([quiz.stream] if quiz else [])
                    + (["bookmarks"] if bookmarks else [])
                )
            ),
            "quizzes_taken": len(quizzes),
            "bookmarks": len(bookmarks),
            "careers_explored": len(career_searches),
        }

        careers_list = []
        if career_searches or quiz or report:
            stream = (quiz.stream if quiz else (report.stream if report else None)) or "Science"
            careers_list = CAREER_FALLBACK.get(stream, [])

        bookmarks_list = [
            {
                "name": b.degree_name,
                "duration": b.duration,
                "fee_range": b.fee_range,
                "entrance_exams": [e.strip() for e in b.entrance_exams.split(",") if e.strip()] if b.entrance_exams else [],
            }
            for b in bookmarks
        ]

        report_id = f"CS-{str(current_user.id).zfill(5)}"

        return {
            "report": {
                "report_id": report_id,
                "name": current_user.name or current_user.email,
                "email": current_user.email,
                "grade": getattr(current_user, "grade", None) or (report.grade if report else None),
                "city": getattr(current_user, "city", None) or (report.city if report else None),
                "stream": quiz.stream if quiz else (report.stream if report else None),
                "confidence": quiz.confidence if quiz else (report.confidence if report else None),
                "subject": career_searches[0].subject if career_searches else (report.subject if report else None),
                "interests": (report.interests if report else None) or current_user.interests,
                "skills": report.skills if report else None,
                "quiz_answers": quiz.answers if quiz else None,
                "careers": careers_list,
                "bookmarked_degrees": bookmarks_list,
                "stats": stats,
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Could not generate report: {str(e)}",
        )


@router.post("/reports")
def reports_history(data: ReportRequest):
    return {
        "email": data.email,
        "career_history": [
            {"stream": "Science", "interest": "AI", "career": "AI Engineer"},
            {"stream": "Science", "interest": "Data", "career": "Data Scientist"},
        ],
    }


@router.post("/reports/save")
def save_report(
    data: SaveReportSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        existing = db.query(Report).filter(Report.user_id == current_user.id).first()
        now = datetime.now(timezone.utc)

        if existing:
            if data.stream is not None:
                existing.stream = data.stream
            if data.confidence is not None:
                existing.confidence = data.confidence
            if data.subject is not None:
                existing.subject = data.subject
            if data.interests is not None:
                existing.interests = data.interests
            if data.skills is not None:
                existing.skills = data.skills
            if data.grade is not None:
                existing.grade = data.grade
            if data.city is not None:
                existing.city = data.city
            existing.updated_at = now
        else:
            new_report = Report(
                user_id=current_user.id,
                stream=data.stream,
                confidence=data.confidence,
                subject=data.subject,
                interests=data.interests,
                skills=data.skills,
                grade=data.grade,
                city=data.city,
                created_at=now,
                updated_at=now,
            )
            db.add(new_report)

        db.commit()
        return {"status": "saved", "message": "Report data saved successfully"}
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e),
        )


@router.post("/reports/bookmark")
def add_bookmark(
    data: BookmarkSchema,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = (
        db.query(Bookmark)
        .filter(
            Bookmark.user_id == current_user.id,
            Bookmark.degree_name == data.degree_name,
        )
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"status": "removed", "message": f"Removed bookmark: {data.degree_name}"}

    bookmark = Bookmark(
        user_id=current_user.id,
        degree_name=data.degree_name,
        duration=data.duration,
        fee_range=data.fee_range,
        entrance_exams=",".join(data.entrance_exams) if data.entrance_exams else None,
        created_at=datetime.now(timezone.utc),
    )
    db.add(bookmark)
    db.commit()
    return {"status": "saved", "message": f"Bookmarked: {data.degree_name}"}


@router.get("/reports/bookmarks")
def get_bookmarks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    bookmarks = db.query(Bookmark).filter(Bookmark.user_id == current_user.id).all()
    return {
        "bookmarks": [
            {
                "id": b.id,
                "degree_name": b.degree_name,
                "duration": b.duration,
                "fee_range": b.fee_range,
                "entrance_exams": [e.strip() for e in b.entrance_exams.split(",") if e.strip()] if b.entrance_exams else [],
            }
            for b in bookmarks
        ]
    }
