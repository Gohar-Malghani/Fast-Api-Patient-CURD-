from fastapi import FastAPI,Path,HTTPException,Query
from pydantic import BaseModel,Field,computed_field
from typing import Annotated,Literal,Optional
from fastapi.responses import JSONResponse
import json


app = FastAPI()

class Patient(BaseModel):

    id: Annotated[str, Field(..., description='ID of the patient', examples=['P001'])]
    name: Annotated[str, Field(..., description='Name of the patient')]
    city: Annotated[str, Field(..., description='City where the patient is living')]
    age: Annotated[int, Field(..., gt=0, lt=120, description='Age of the patient')]
    gender: Annotated[Literal['male', 'female', 'others'], Field(..., description='Gender of the patient')]
    height: Annotated[float, Field(..., gt=0, description='Height of the patient in mtrs')]
    weight: Annotated[float, Field(..., gt=0, description='Weight of the patient in kgs')]

    @computed_field
    @property
    def bmi(self) -> float:
        bmi = round(self.weight/(self.height**2),2)
        return bmi
    
    @computed_field
    @property
    def verdict(self) -> str:

        if self.bmi < 18.5:
            return 'Underweight'
        elif self.bmi < 25:
            return 'Normal'
        elif self.bmi < 30:
            return 'Normal'
        else:
            return 'Obese'
class PatientUpadate(BaseModel):
    name:Annotated[Optional[str],Field(default=None)]
    city:Annotated[Optional[str],Field(default=None)]
    age:Annotated[Optional[int],Field(default=None)]
    gender:Annotated[Optional[Literal['male','female','other']],Field(default=None)]
    height:Annotated[Optional[float],Field(default=None)]
    weight:Annotated[Optional[float],Field(default=None)]

    
def load_data():
    with open('patients.json','r') as f:
        data = json.load(f)
        return data

def save_data(data):
    with open('patients.json','w') as f:
        json.dump(data,f)

@app.get('/')
def home():
    return{'message':'Welcome to the Patient LMS'}

@app.get('/about')
def about():
    return{'message':"Here you can check patient info"}


@app.get('/view')
def view():
    data = load_data()
    return data

@app.get('/patient/{patient_id}')
def patient(patient_id:str=Path(...,description='Patient id')):
    data = load_data()
    if patient_id in data:
        return data[patient_id]
    raise HTTPException(status_code=404,detail='Patient not found')

@app.get('/sort')
def sort(sort_by:str=Query(...,description='Sort the Patient Data'),order:str=Query('acs',description='Order the Patient Data')):
    valied_filed = ['height','weight','bmi']
    if sort_by not in valied_filed:
        raise HTTPException(status_code=404,detail=f'Patient not found check the valied_filed {valied_filed}')
    
    if order not in ['acs','decs']:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    data = load_data()

    sort_order = True if order=='decs' else False
    sorted_order = sorted(data.values(),key=lambda x:x.get(sort_by,0),reverse=sort_order)

    return sorted_order

@app.post('/create')
def create(patient:Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400,detail='pateint already exist')
    data[patient.id]=patient.model_dump(exclude=['id'])
    save_data(data)

    return JSONResponse(status_code=200,content={'message':"Patient add Successfully"})

@app.put('/edit/{patient_id}')
def update_patient(patient_id:str,patient_update:PatientUpadate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not exist')
    exist_patient_info=data[patient_id]
    patient_update_info=patient_update.model_dump(exclude_unset=True)
    for key,value in patient_update_info.items():
        exist_patient_info[key] = value
    exist_patient_info['id'] = patient_id
    patient_pydantic_info=Patient(**exist_patient_info)
    exist_patient_info=patient_pydantic_info.model_dump(exclude='id')
    save_data(data)

    return JSONResponse(status_code=200,content={'message':'Patient update successfully'})
    
@app.delete('/delete/{patient_id}')
def delete_patient(patient_id:str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404,detail='Patient not found')
    
    del data[patient_id]

    save_data(data)

    return JSONResponse(status_code=200,content={'message':'Patient delete Successfully'})
  





    
