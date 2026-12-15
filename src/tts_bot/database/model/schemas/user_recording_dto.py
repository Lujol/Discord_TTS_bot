from discord import SelectOption
from pydantic import BaseModel


class UserRecordingDTO(BaseModel):
    file_name:str
    label:str
    duration:float
    time_stamp : int
    

    def to_select_option(self) -> SelectOption:
        
        assert isinstance(self.label, str)
        assert isinstance(self.file_name, str)
        
        return SelectOption(
            label= self.label,
            value= self.file_name
        )