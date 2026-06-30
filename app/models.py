from datetime import datetime
from sqlalchemy import Column,Integer,Text,DateTime

from app.database import Base
class SoftwareFactoryRecord(Base):
    __tablename__="software_factory_records"
    id=Column(Integer,primary_key=True,index=True,autoincrement=True)
    user_requirement=Column(Text,nullable=False)
    requirement_analysis=Column(Text,nullable=True)
    module_design = Column(Text, nullable=True)
    database_design = Column(Text, nullable=True)
    api_design = Column(Text, nullable=True)
    page_design = Column(Text, nullable=True)
    code_result = Column(Text, nullable=True)
    test_cases = Column(Text, nullable=True)
    readme_result = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.now)