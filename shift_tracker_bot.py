#!/usr/bin/env python3
"""
Monster Energy Shift Tracker WhatsApp Bot
Tracks shift details including Monster/Predator, date, location, time, expenses, and comments.
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from flask import Flask, request, jsonify
from twilio.twiml.messaging_response import MessagingResponse
import re

@dataclass
class ShiftRecord:
    """Data structure for shift records"""
    shift_type: str  # Monster or Predator
    date: str
    location: str
    time_from: str
    time_to: str
    extra_expenditure: str
    comments: str
    total_hours: float
    timestamp: str

class ShiftTrackerBot:
    def __init__(self, data_file: str = "shift_records.json"):
        self.data_file = data_file
        self.conversation_states = {}  # Track user conversation states
        self.load_data()
    
    def load_data(self):
        """Load existing shift records from JSON file"""
        if os.path.exists(self.data_file):
            with open(self.data_file, 'r') as f:
                data = json.load(f)
                self.shift_records = [ShiftRecord(**record) for record in data.get('records', [])]
        else:
            self.shift_records = []
    
    def save_data(self):
        """Save shift records to JSON file"""
        data = {
            'records': [asdict(record) for record in self.shift_records]
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def get_user_state(self, phone_number: str) -> Dict:
        """Get current conversation state for user"""
        return self.conversation_states.get(phone_number, {})
    
    def set_user_state(self, phone_number: str, state: Dict):
        """Set conversation state for user"""
        self.conversation_states[phone_number] = state
    
    def clear_user_state(self, phone_number: str):
        """Clear conversation state for user"""
        if phone_number in self.conversation_states:
            del self.conversation_states[phone_number]
    
    def calculate_hours(self, time_from: str, time_to: str) -> float:
        """Calculate total hours from time strings"""
        try:
            # Parse time strings (format: "HH:MM")
            from_time = datetime.strptime(time_from, "%H:%M")
            to_time = datetime.strptime(time_to, "%H:%M")
            
            # Handle overnight shifts
            if to_time < from_time:
                to_time += timedelta(days=1)
            
            duration = to_time - from_time
            return round(duration.total_seconds() / 3600, 2)
        except ValueError:
            return 0.0
    
    def get_current_month(self) -> str:
        """Get current month name"""
        return datetime.now().strftime("%B %Y")
    
    def get_monthly_hours(self) -> float:
        """Calculate total hours for current month"""
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        monthly_hours = 0.0
        for record in self.shift_records:
            # Parse DD-MM-YYYY format
            record_date = datetime.strptime(record.date, "%d-%m-%Y")
            if record_date.month == current_month and record_date.year == current_year:
                monthly_hours += record.total_hours
        
        return monthly_hours
    
    def get_total_shifts(self) -> int:
        """Get total number of shifts recorded"""
        return len(self.shift_records)
    
    def get_shift_history(self, limit: int = 10) -> List[Dict]:
        """Get recent shift history"""
        recent_shifts = sorted(self.shift_records, key=lambda x: x.timestamp, reverse=True)[:limit]
        return [
            {
                'shift_type': shift.shift_type,
                'date': shift.date,
                'location': shift.location,
                'hours': shift.total_hours
            }
            for shift in recent_shifts
        ]
    
    def process_message(self, phone_number: str, message_body: str) -> str:
        """Process incoming WhatsApp message"""
        message_body = message_body.strip().lower()
        
        # Check if user wants to see total shifts
        if any(keyword in message_body for keyword in ['total', 'count', 'shifts count', 'how many']):
            return self.get_total_shifts_response()
        
        # Check if user wants to see details/history
        if any(keyword in message_body for keyword in ['details', 'history', 'record', 'previous', 'shifts']):
            return self.get_shift_history_response()
        
        # Check if user wants to start new shift entry
        if message_body in ['hi', 'hello', 'start', 'new shift', 'add shift']:
            return self.start_shift_entry(phone_number)
        
        # Check if user is in conversation flow
        state = self.get_user_state(phone_number)
        if state:
            return self.handle_conversation_flow(phone_number, message_body, state)
        
        # Default response
        return ("Hi! I'm your Monster Energy Shift Tracker bot! 🎯\n\n"
                "Send 'hi' to start recording a new shift\n"
                "Send 'details' to see your shift history\n"
                "Send 'total' to see total shifts count")
    
    def start_shift_entry(self, phone_number: str) -> str:
        """Start new shift entry conversation"""
        self.set_user_state(phone_number, {
            'step': 1,
            'data': {}
        })
        
        return ("Let's record your shift! 📝\n\n"
                "1️⃣ *Monster or Predator?*\n"
                "Please type: Monster or Predator")
    
    def handle_conversation_flow(self, phone_number: str, message: str, state: Dict) -> str:
        """Handle conversation flow for shift entry"""
        step = state['step']
        data = state['data']
        
        if step == 1:  # Monster or Predator
            if message in ['monster', 'predator']:
                data['shift_type'] = message.title()
                state['step'] = 2
                self.set_user_state(phone_number, state)
                return ("2️⃣ *Date of shift?*\n"
                        "Please enter date in format: DD-MM-YYYY\n"
                        "Example: 15-01-2024")
            else:
                return "Please type either 'Monster' or 'Predator'"
        
        elif step == 2:  # Date
            try:
                # Validate DD-MM-YYYY format
                datetime.strptime(message, "%d-%m-%Y")
                data['date'] = message
                state['step'] = 3
                self.set_user_state(phone_number, state)
                return ("3️⃣ *Location/Event?*\n"
                        "Please enter the location or event name")
            except ValueError:
                return "Please enter date in correct format: DD-MM-YYYY\nExample: 15-01-2024"
        
        elif step == 3:  # Location
            data['location'] = message
            state['step'] = 4
            self.set_user_state(phone_number, state)
            return ("4️⃣ *Time (from - to)?*\n"
                    "Please enter time in format: HH:MM - HH:MM\n"
                    "Example: 09:00 - 17:00")
        
        elif step == 4:  # Time
            try:
                # Parse time format
                time_match = re.match(r'(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})', message)
                if time_match:
                    time_from, time_to = time_match.groups()
                    data['time_from'] = time_from
                    data['time_to'] = time_to
                    data['total_hours'] = self.calculate_hours(time_from, time_to)
                    state['step'] = 5
                    self.set_user_state(phone_number, state)
                    return ("5️⃣ *Any Extra Expenditure?*\n"
                            "Enter amount or type 'none' if no extra expenses")
                else:
                    return "Please enter time in correct format: HH:MM - HH:MM\nExample: 09:00 - 17:00"
            except:
                return "Please enter time in correct format: HH:MM - HH:MM\nExample: 09:00 - 17:00"
        
        elif step == 5:  # Extra Expenditure
            data['extra_expenditure'] = message
            state['step'] = 6
            self.set_user_state(phone_number, state)
            return ("6️⃣ *Any Comments?*\n"
                    "Add any additional notes or type 'none'")
        
        elif step == 6:  # Comments
            data['comments'] = message
            data['timestamp'] = datetime.now().isoformat()
            
            # Create and save shift record
            shift_record = ShiftRecord(
                shift_type=data['shift_type'],
                date=data['date'],
                location=data['location'],
                time_from=data['time_from'],
                time_to=data['time_to'],
                extra_expenditure=data['extra_expenditure'],
                comments=data['comments'],
                total_hours=data['total_hours'],
                timestamp=data['timestamp']
            )
            
            self.shift_records.append(shift_record)
            self.save_data()
            self.clear_user_state(phone_number)
            
            # Generate acknowledgment message
            monthly_hours = self.get_monthly_hours()
            current_month = self.get_current_month()
            total_shifts = self.get_total_shifts()
            
            return (f"✅ *Shift Recorded Successfully!*\n\n"
                    f"�� *Summary:*\n"
                    f"• Type: {shift_record.shift_type}\n"
                    f"• Date: {shift_record.date}\n"
                    f"• Location: {shift_record.location}\n"
                    f"• Hours: {shift_record.total_hours}\n"
                    f"• Expenses: {shift_record.extra_expenditure}\n\n"
                    f"📈 *Monthly Stats for {current_month}:*\n"
                    f"• Total Hours: {monthly_hours}\n"
                    f"• Total Shifts: {total_shifts}\n\n"
                    f"Send 'details' to see your shift history! 📋")
        
        return "Something went wrong. Please start over by sending 'hi'"
    
    def get_shift_history_response(self) -> str:
        """Generate shift history response"""
        history = self.get_shift_history(5)  # Last 5 shifts
        
        if not history:
            return "📋 No shift records found. Send 'hi' to start recording your first shift!"
        
        response = "📋 *Your Recent Shifts:*\n\n"
        for i, shift in enumerate(history, 1):
            response += f"{i}. *{shift['shift_type']}* - {shift['date']}\n"
            response += f"   📍 {shift['location']}\n"
            response += f"   ⏰ {shift['hours']} hours\n\n"
        
        monthly_hours = self.get_monthly_hours()
        current_month = self.get_current_month()
        total_shifts = self.get_total_shifts()
        response += f"📊 *Total hours this month ({current_month}): {monthly_hours}*\n"
        response += f"📊 *Total shifts recorded: {total_shifts}*"
        
        return response
    
    def get_total_shifts_response(self) -> str:
        """Generate total shifts response"""
        total_shifts = self.get_total_shifts()
        monthly_hours = self.get_monthly_hours()
        current_month = self.get_current_month()
        
        if total_shifts == 0:
            return "📊 *No shifts recorded yet!*\n\nSend 'hi' to start recording your first shift! 🎯"
        
        response = f"📊 *Your Shift Statistics:*\n\n"
        response += f"🎯 *Total Shifts Recorded: {total_shifts}*\n"
        response += f"📈 *Total Hours This Month ({current_month}): {monthly_hours}*\n\n"
        
        # Calculate average hours per shift
        if total_shifts > 0:
            total_hours = sum(record.total_hours for record in self.shift_records)
            avg_hours = round(total_hours / total_shifts, 2)
            response += f"📊 *Average Hours Per Shift: {avg_hours}*\n"
        
        # Count Monster vs Predator shifts
        monster_count = sum(1 for record in self.shift_records if record.shift_type == "Monster")
        predator_count = sum(1 for record in self.shift_records if record.shift_type == "Predator")
        
        response += f"\n🎯 *Shift Breakdown:*\n"
        response += f"• Monster Shifts: {monster_count}\n"
        response += f"• Predator Shifts: {predator_count}\n\n"
        response += f"Send 'details' to see your shift history! 📋"
        
        return response

# Initialize the bot
bot = ShiftTrackerBot()

# Flask app for webhook
app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    """Handle incoming WhatsApp messages"""
    try:
        # Get message details from Twilio webhook
        message_body = request.form.get('Body', '').strip()
        phone_number = request.form.get('From', '').replace('whatsapp:', '')
        
        # Process message with bot
        response_text = bot.process_message(phone_number, message_body)
        
        # Create TwiML response
        twiml_response = MessagingResponse()
        twiml_response.message(response_text)
        
        return str(twiml_response)
    
    except Exception as e:
        print(f"Error processing message: {e}")
        twiml_response = MessagingResponse()
        twiml_response.message("Sorry, there was an error processing your request. Please try again.")
        return str(twiml_response)

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "records_count": len(bot.shift_records)})

if __name__ == '__main__':
    print("🤖 Monster Energy Shift Tracker Bot Starting...")
    print("📊 Current records:", len(bot.shift_records))
    print("🌐 Webhook URL: https://your-domain.com/webhook")
    app.run(debug=True, host='0.0.0.0', port=8000)
