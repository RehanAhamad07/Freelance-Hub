import os

def fallback_job_description(title, category='Freelance', skills=None, budget=None, delivery_time=None):
    skills = skills or []
    skill_list = ', '.join(skills) if skills else 'relevant technical skills'
    skills_bullets = '\n'.join([f"- {s}" for s in skills]) if skills else "- Proficiency in relevant tools and technologies\n- Strong attention to detail\n- Excellent communication skills"
    budget_line = f"**Budget:** ${budget} (negotiable for the right candidate)" if budget else ""
    timeline_str = f" ({delivery_time})" if delivery_time else ""

    return f"""We are looking for a skilled professional to help us with "{title}".

**Project Overview:**
This {category or 'freelance'} project requires an experienced individual who can deliver high-quality results within the specified timeline. The ideal candidate will bring both technical expertise and creative problem-solving to ensure the project exceeds expectations.

**Key Responsibilities:**
- Understand the project requirements and provide a clear execution plan
- Deliver work that meets professional quality standards
- Communicate progress regularly and be open to feedback
- Complete all deliverables within the agreed timeline{timeline_str}

**Required Skills:**
{skills_bullets}

**What Success Looks Like:**
A completed project that meets all requirements, delivered on time, with professional quality that we can build upon. We value clear communication and a collaborative working relationship.

{budget_line}

We look forward to reviewing your proposal!"""


def fallback_cover_letter(freelancer_name, freelancer_bio, freelancer_skills=None, job_title='the job', job_description=''):
    freelancer_skills = freelancer_skills or []
    relevant_skills = ', '.join(freelancer_skills[:4]) if freelancer_skills else 'relevant expertise'
    bio_snippet = freelancer_bio[:100] if freelancer_bio else 'a dedicated professional with proven experience'

    return f"""Hi there,

I came across your project "{job_title}" and I'm very excited about the opportunity to work with you on this.

**Why I'm a great fit:**
As {bio_snippet}, I bring hands-on experience in {relevant_skills} that directly aligns with what you're looking for. I've successfully completed similar projects and understand the nuances involved in delivering quality results.

**My approach:**
I believe in starting with a thorough understanding of your vision and goals. I'll create a clear roadmap with milestones so you always know the progress. Communication is key — I'm responsive and open to feedback throughout the process.

**What you can expect:**
- Professional, high-quality deliverables
- Regular progress updates and transparent communication
- Timely delivery with attention to every detail
- Post-delivery support to ensure everything meets your expectations

I'd love to discuss this project further and share some relevant examples from my portfolio. I'm confident I can deliver results that exceed your expectations.

Looking forward to hearing from you!

Best regards,
{freelancer_name or 'Your Freelancer'}"""


def generate_job_description(title, category='', skills=None, budget=None, delivery_time=None):
    # If Gemini API key is available in environment, we could call Google GenAI, else use template
    return fallback_job_description(title, category, skills, budget, delivery_time)


def generate_proposal_cover_letter(freelancer_name, freelancer_bio, freelancer_skills=None, job_title='', job_description=''):
    return fallback_cover_letter(freelancer_name, freelancer_bio, freelancer_skills, job_title, job_description)
