from sqlalchemy import Column, Integer, String, ForeignKey, CheckConstraint

from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    full_name = Column(String(100), nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    password = Column(String, nullable=False)
    role = Column(String(20), nullable=False)

    __table_args__ = (
        CheckConstraint(
            "role IN ('admin', 'teacher', 'student')",
            name="check_user_role"
        ),
    )

    taught_courses = relationship("Course", back_populates="teacher")


class Course(Base):
    __tablename__ = "courses"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)

    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    teacher = relationship("User", back_populates="taught_courses")
    students = relationship("CourseStudent", back_populates="course")
    grades = relationship("Grade", back_populates="course")


class CourseStudent(Base):
    __tablename__ = "course_students"

    course_id = Column(
        Integer,
        ForeignKey("courses.id"),
        primary_key=True
    )
    student_id = Column(
        Integer,
        ForeignKey("users.id"),
        primary_key=True
    )

    course = relationship("Course", back_populates="students")
    student = relationship("User")


class Grade(Base):
    __tablename__ = "grades"

    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id"), nullable=False)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    score = Column(Integer, nullable=False)

    __table_args__ = (
        CheckConstraint("score BETWEEN 0 AND 100", name="check_score"),
    )

    student = relationship("User", foreign_keys=[student_id])
    teacher = relationship("User", foreign_keys=[teacher_id])
    course = relationship("Course", back_populates="grades")