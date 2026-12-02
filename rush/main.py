VALID_ROOMS = ["Room A", "Room B"]
OPEN_TIME = "10:00"   # เวลาเปิดร้าน (600 นาที)
CLOSE_TIME = "18:00"  # เวลาปิดร้าน (1080 นาที)
MAX_HOURS = 4         # จองได้สูงสุดไม่เกิน 4 ชั่วโมงต่อคน


def time_to_minutes(time_str):
    """
    ฟังก์ชันช่วยแปลงเวลา 'HH:MM' ให้เป็นนาที (เช่น '10:30' -> 630)
    ถ้าพิมพ์รูปแบบผิดจะคืนค่า None
    """
    try:
        parts = time_str.split(":")
        if len(parts) != 2:
            return None
        hours = int(parts[0])
        minutes = int(parts[1])
        if hours < 0 or hours > 23 or minutes < 0 or minutes > 59:
            return None
        return hours * 60 + minutes
    except ValueError:
        return None


def minutes_to_time(total_minutes):
    """แปลงนาทีกลับเป็นข้อความ 'HH:MM' (เช่น 690 -> '11:30')"""
    hours = total_minutes // 60
    minutes = total_minutes % 60
    return f"{hours:02d}:{minutes:02d}"


def show_menu():
    """ฟังก์ชันที่ 1: แสดงเมนูหลัก"""
    print("\n" + "=" * 38)
    print("   MUSIC ROOM BOOKING SYSTEM")
    print("=" * 38)
    print("1. Book a Room (จองห้องซ้อม)")
    print("2. View All Bookings (ดูตารางจองทั้งหมด)")
    print("3. Cancel Booking (ยกเลิกการจอง)")
    print("4. Search & Summary (ค้นหาและสรุปสถิติ)")
    print("5. Exit (ออกจากโปรแกรม)")
    print("=" * 38)


def is_slot_available(bookings, room, new_start, new_end):
    """
    ฟังก์ชันที่ 2: เช็กเวลาชนกัน (Time Overlap Detection)
    Rule 1: ห้ามจองห้องเดียวกันในเวลาที่เหลื่อมกัน
    สูตรเช็กเวลาชนกัน: (เริ่มใหม่ < จบเก่า) และ (จบใหม่ > เริ่มเก่า)
    """
    for item in bookings:
        if item["room"] == room:
            if new_start < item["end_min"] and new_end > item["start_min"]:
                return False  # เวลาชนกัน!
    return True


def count_user_hours(bookings, name):
    """
    ฟังก์ชันที่ 3: นับชั่วโมงรวมที่คนๆ นี้จองไปแล้ว
    ใช้ประกอบ Rule 2: จำกัดโควตาไม่เกิน MAX_HOURS
    """
    total = 0
    for item in bookings:
        if item["name"].lower() == name.lower():
            total += item["hours"]
    return total


def add_booking(bookings, next_id):
    """ฟังก์ชันที่ 4: เพิ่มการจองใหม่ (ระบุเวลาเริ่มเองได้ เช่น 10:30)"""
    print("\n--- Book a Room ---")
    name = input("Enter your name: ").strip()
    if not name:
        print("Error: Name cannot be empty!")
        return next_id

    # เลือกห้อง
    print(f"Available Rooms: {', '.join(VALID_ROOMS)}")
    room = input("Select room ( Room A): ").strip()
    if room not in VALID_ROOMS:
        print("Error: Invalid room name.")
        return next_id

    # กรอกเวลาเริ่มต้นแบบอิสระ (เช่น 10:30)
    print(f"Operating Hours: {OPEN_TIME} - {CLOSE_TIME}")
    start_str = input("Enter start time (HH:MM): ").strip()
    start_min = time_to_minutes(start_str)
    if start_min is None:
        print("Error: Invalid time format. Please use HH:MM (e.g., 10:30).")
        return next_id

    # กรอกจำนวนชั่วโมง
    try:
        hours = int(input(f"How many hours? (1-{MAX_HOURS}): "))
        if hours < 1 or hours > MAX_HOURS:
            print(f"Error: Hours must be between 1 and {MAX_HOURS}.")
            return next_id
    except ValueError:
        print("Error: Please enter a valid number.")
        return next_id

    # เช็ก Rule 2: โควตาชั่วโมงรวมต่อคน
    current_hours = count_user_hours(bookings, name)
    if current_hours + hours > MAX_HOURS:
        print(f"Rejected: {name} already booked {current_hours} hr(s). Max limit is {MAX_HOURS} hrs.")
        return next_id

    # คำนวณเวลาสิ้นสุด
    end_min = start_min + (hours * 60)
    open_min = time_to_minutes(OPEN_TIME)
    close_min = time_to_minutes(CLOSE_TIME)

    # เช็กว่าอยู่ในเวลาเปิด-ปิดร้านไหม
    if start_min < open_min or end_min > close_min:
        print(f"Rejected: Booking must be within operating hours ({OPEN_TIME} - {CLOSE_TIME}).")
        return next_id

    # เช็ก Rule 1: เวลาชนกับคิวอื่นในห้องเดียวกันไหม
    if not is_slot_available(bookings, room, start_min, end_min):
        print(f"Rejected: {room} is already booked during {minutes_to_time(start_min)}-{minutes_to_time(end_min)}!")
        return next_id

    # บันทึกลง List
    time_display = f"{minutes_to_time(start_min)}-{minutes_to_time(end_min)}"
    bookings.append({
        "id": next_id,
        "name": name,
        "room": room,
        "time_str": time_display,
        "start_min": start_min,
        "end_min": end_min,
        "hours": hours
    })
    print(f"Success! Booked {room} ({time_display}) [ID: {next_id}].")
    return next_id + 1


def view_bookings(bookings):
    """ฟังก์ชันที่ 5: แสดงรายการจองทั้งหมด"""
    print("\n--- All Bookings ---")
    if not bookings:
        print("No bookings found.")
        return

    for item in bookings:
        print(
            f"ID: {item['id']} | Name: {item['name']} | "
            f"Room: {item['room']} | Time: {item['time_str']} ({item['hours']} hr)"
        )

def cancel_booking(bookings):
    """
    ฟังก์ชันที่ 6: ยกเลิกการจองตาม ID
    Rule 3: ปฏิเสธหาก ID ไม่มีอยู่จริง
    """
    print("\n--- Cancel Booking ---")
    if not bookings:
        print("No bookings to cancel.")
        return

    try:
        target_id = int(input("Enter Booking ID to cancel: "))
    except ValueError:
        print("Error: Please enter a valid numeric ID.")
        return

    for item in bookings:
        if item["id"] == target_id:
            bookings.remove(item)
            print(f"Success! Booking ID {target_id} has been canceled.")
            return

    print(f"Error: Booking ID {target_id} not found.")


def search_and_summary(bookings):
    """ฟังก์ชันที่ 7: ค้นหาตามชื่อ + สรุปสถิติชั่วโมงใช้งาน"""
    print("\n--- Search & Summary ---")
    if not bookings:
        print("No data available to process.")
        return

    # 1. ค้นหาตามชื่อ (Conditional Search)
    search_name = input("Enter name to search (or press Enter to skip): ").strip()
    if search_name:
        found = False
        print(f"Search results for '{search_name}':")
        for item in bookings:
            if search_name.lower() in item["name"].lower():
                print(f"  - ID: {item['id']} | {item['room']} ({item['time_str']})")
                found = True
        if not found:
            print("  No matching records found.")

    # 2. สรุปชั่วโมงการใช้งานรวมและแยกตามห้อง (Summary & Max)
    total_hours = 0
    room_a_hours = 0
    room_b_hours = 0
    for item in bookings:
        total_hours += item["hours"]
        if item["room"] == "Room A":
            room_a_hours += item["hours"]
        elif item["room"] == "Room B":
            room_b_hours += item["hours"]

    print("\n[Summary Report]")
    print(f"Total Bookings     : {len(bookings)} records ({total_hours} hrs)")
    print(f"Room A Total Usage : {room_a_hours} hrs")
    print(f"Room B Total Usage : {room_b_hours} hrs")

    if room_a_hours > room_b_hours:
        print("Most Popular       : Room A")
    elif room_b_hours > room_a_hours:
        print("Most Popular       : Room B")
    else:
        print("Most Popular       : Tied (Equal usage)")


def main():
    bookings = []
    next_id = 1

    while True:
        show_menu()
        choice = input("Choose an option (1-5): ").strip()

        if choice == "1":
            next_id = add_booking(bookings, next_id)
        elif choice == "2":
            view_bookings(bookings)
        elif choice == "3":
            cancel_booking(bookings)
        elif choice == "4":
            search_and_summary(bookings)
        elif choice == "5":
            print("Exiting program. Goodbye!")
            break
        else:
            print("Invalid choice! Please select 1-5.")

if __name__ == "__main__":
    main()
    input("\nPress Enter to close...")
    
