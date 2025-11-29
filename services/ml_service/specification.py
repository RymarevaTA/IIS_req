from pydantic import BaseModel, Field, validator
from typing import Optional

class StudentFeatures(BaseModel):
    Age: int = Field(ge=15, le=18, description="Возраст студента от 15 до 18 лет")
    Gender: str = Field(description="Пол студента")
    Ethnicity: str = Field(description="Этническая принадлежность")
    ParentalEducation: str = Field(description="Образование родителей")
    StudyTimeWeekly: float = Field(ge=0, le=20, description="Время учебы в неделю от 0 до 20 часов")
    Absences: int = Field(ge=0, le=30, description="Количество пропусков от 0 до 30")
    Tutoring: str = Field(description="Репетиторство")
    ParentalSupport: str = Field(description="Поддержка родителей")
    Extracurricular: str = Field(description="Внеучебная активность")
    Sports: str = Field(description="Занятия спортом")
    Music: str = Field(description="Занятия музыкой")
    Volunteering: str = Field(description="Волонтерство")
    GradeClass: str = Field(description="Класс/группа (например, 10A)")

    @validator('Gender')
    def validate_gender(cls, v):
        if v not in ['Male', 'Female']:
            raise ValueError('Gender must be either "Male" or "Female"')
        return v

    @validator('Ethnicity')
    def validate_ethnicity(cls, v):
        if v not in ['Caucasian', 'African American', 'Asian', 'Other']:
            raise ValueError('Ethnicity must be one of: "Caucasian", "African American", "Asian", "Other"')
        return v

    @validator('ParentalEducation')
    def validate_parental_education(cls, v):
        valid_values = ['None', 'High School', 'Some College', "Bachelor's", 'Higher']
        if v not in valid_values:
            raise ValueError(f'ParentalEducation must be one of: {valid_values}')
        return v

    @validator('Tutoring')
    def validate_tutoring(cls, v):
        if v not in ['Yes', 'No']:
            raise ValueError('Tutoring must be either "Yes" or "No"')
        return v

    @validator('ParentalSupport')
    def validate_parental_support(cls, v):
        valid_values = ['None', 'Low', 'Moderate', 'High', 'Very High']
        if v not in valid_values:
            raise ValueError(f'ParentalSupport must be one of: {valid_values}')
        return v

    @validator('Extracurricular')
    def validate_extracurricular(cls, v):
        if v not in ['Yes', 'No']:
            raise ValueError('Extracurricular must be either "Yes" or "No"')
        return v

    @validator('Sports')
    def validate_sports(cls, v):
        if v not in ['Yes', 'No']:
            raise ValueError('Sports must be either "Yes" or "No"')
        return v

    @validator('Music')
    def validate_music(cls, v):
        if v not in ['Yes', 'No']:
            raise ValueError('Music must be either "Yes" or "No"')
        return v

    @validator('Volunteering')
    def validate_volunteering(cls, v):
        if v not in ['Yes', 'No']:
            raise ValueError('Volunteering must be either "Yes" or "No"')
        return v

    class Config:
        schema_extra = {
            "example": {
                "Age": 16,
                "Gender": "Female",
                "Ethnicity": "Caucasian",
                "ParentalEducation": "Bachelor's",
                "StudyTimeWeekly": 10.5,
                "Absences": 5,
                "Tutoring": "No",
                "ParentalSupport": "Moderate",
                "Extracurricular": "Yes",
                "Sports": "No",
                "Music": "Yes",
                "Volunteering": "No"
            }
        }

class PredictionResponse(BaseModel):
    item_id: int
    predict: float