"""Keycloak REALM roles."""
FACULTY = 'french_tutor_faculty'
STUDENT = 'french_tutor_student'


def app_role(realm_roles) -> str | None:
    if FACULTY in realm_roles:
        return 'faculty'
    if STUDENT in realm_roles:
        return 'student'
    return None
