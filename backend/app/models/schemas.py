from pydantic import BaseModel
from typing import Optional
from datetime import datetime
class SystemStatus(BaseModel):
    system_name: str = "MathDrive AI"
    status: str = "running"
    mode: str = "monitor"
    camera_connected: bool = False
    gps_connected: bool = False
    obd_connected: bool = False
class ModeRequest(BaseModel):
    mode: str
class TelemetryData(BaseModel):
    speed: Optional[float] = None
    engine_temperature: Optional[float] = None
    fuel_level: Optional[float] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timestamp: datetime = datetime.now()
class AlertData(BaseModel):
    module: str
    severity: str
    message: str
    timestamp: datetime = datetime.now()