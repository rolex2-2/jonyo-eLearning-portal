def generate_learner_password(full_name, adm_no):
    first_initial = full_name[0].upper()
    return f"{first_initial}-{adm_no}"

def generate_teacher_password(staff_id):
    return f"V-{staff_id}"

def generate_admin_password(staff_id):
    return f"V-{staff_id}"