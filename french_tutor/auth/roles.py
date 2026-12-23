"""Keycloak REALM roles. Client roles of the same name are not seen."""
FACULTY = 'french_tutor_faculty'
STUDENT = 'french_tutor_student'


def app_role(realm_roles) -> str | None:
    """'faculty', 'student', or None for no access."""
    if FACULTY in realm_roles:
        return 'faculty'
    if STUDENT in realm_roles:
        return 'student'
    return None
