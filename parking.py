import threading
import uuid
import math
from datetime import datetime, timedelta

class Vehicle:
    def __init__(self, plate_number, vehicle_type, has_monthly_pass=False):
        self.plate_number = plate_number
        self.vehicle_type = vehicle_type  
        self.has_monthly_pass = has_monthly_pass

class EVehicle(Vehicle):
   
    def __init__(self, plate_number, needs_charging=False):
        super().__init__(plate_number, "ev")
        self.needs_charging = needs_charging

class ParkingSlot:
    def __init__(self, slot_id, slot_type):
        self.slot_id = slot_id
        self.slot_type = slot_type
        self.is_free = True

class Ticket:
    def __init__(self, vehicle, slot):
        self.ticket_id = uuid.uuid4().hex[:6].upper()
        self.vehicle = vehicle
        self.slot = slot
       
        self.entry_time = datetime.now() - timedelta(hours=3, minutes=30)


class FeeCalculator:
    """Handles Domain-specific calculations (C1)"""
    RATES = {"car": 20, "bike": 10, "ev": 25, "handicapped": 5}
    
    @staticmethod
    def calculate(ticket, is_lost=False):
        if ticket.vehicle.has_monthly_pass:
            return 0.0
        
        if is_lost:
            return 500.0 
            
        duration = datetime.now() - ticket.entry_time
        
        hours = math.ceil(duration.total_seconds() / 3600)
        
        base_fee = hours * FeeCalculator.RATES.get(ticket.vehicle.vehicle_type, 20)
        
       
        if isinstance(ticket.vehicle, EVehicle) and ticket.vehicle.needs_charging:
            base_fee += 50
            
        return float(base_fee)


class ParkingLot:
    def __init__(self, name):
        self.name = name
        self.slots = []
        self.active_tickets = {}
        self.lock = threading.Lock() 

    def add_slot(self, slot):
        self.slots.append(slot)

   
    def _find_available_slot(self, v_type):
        if not v_type: return None
        for slot in self.slots:
            if slot.is_free and slot.slot_type == v_type:
                return slot
        return None

    def process_entry(self, vehicle):
       
        if not vehicle or not vehicle.plate_number:
            print("ERROR: Invalid Vehicle Information.")
            return

        with self.lock:
            slot = self._find_available_slot(vehicle.vehicle_type)
            if not slot:
                print(f"ENTRY REJECTED: No {vehicle.vehicle_type} slots available.")
                return

            slot.is_free = False
            ticket = Ticket(vehicle, slot)
            self.active_tickets[vehicle.plate_number] = ticket
            print(f"ENTRY GRANTED: Vehicle {vehicle.plate_number} at Slot {slot.slot_id}")

    def process_exit(self, plate_number, ticket_lost=False):
        with self.lock:
        
            ticket = self.active_tickets.get(plate_number)
            if not ticket:
                print(f"SECURITY ALERT: Vehicle {plate_number} not found in system.")
                return

            total_fee = FeeCalculator.calculate(ticket, ticket_lost)
            
        
            ticket.slot.is_free = True
            del self.active_tickets[plate_number]
            
            self._print_receipt(ticket, total_fee)

    def _print_receipt(self, ticket, fee):
        print(f"\n--- {self.name} RECEIPT ---")
        print(f"Ticket ID: {ticket.ticket_id}")
        print(f"Vehicle  : {ticket.vehicle.plate_number} ({ticket.vehicle.vehicle_type})")
        print(f"Amount   : INR {fee}")
        print(f"---------------------------\n")


if __name__ == "__main__":
    # Setup
    mall_parking = ParkingLot("Student Marketplace")
    mall_parking.add_slot(ParkingSlot(101, "car"))
    mall_parking.add_slot(ParkingSlot(201, "ev"))
    mall_parking.add_slot(ParkingSlot(301, "bike"))

    # Test Scenarios
    v1 = EVehicle("EV-888", needs_charging=True) 
    v2 = Vehicle("MH-01-123", "car", has_monthly_pass=True) 
    v3 = Vehicle("BK-99", "bike")

    threads = [
        threading.Thread(target=mall_parking.process_entry, args=(v1,)),
        threading.Thread(target=mall_parking.process_entry, args=(v2,)),
        threading.Thread(target=mall_parking.process_entry, args=(v3,))
    ]

    for t in threads: t.start()
    for t in threads: t.join()

   
    mall_parking.process_exit("EV-888")      
    mall_parking.process_exit("MH-01-123")  
    mall_parking.process_exit("UNKNOWN-001") 