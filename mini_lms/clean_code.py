"""Tutorial 3, Part 4: original exercise and two behavior-preserving passes."""

from datetime import datetime

EnrollmentRecord = tuple[int, int, int, datetime]
ACTIVE_STATUS = 1


def proc(d, f, x):
    r = []
    for i in d:
        if i[2] == 1:
            if f:
                r.append(i)
            elif i[3] <= x:
                r.append(i)
    return r


def filter_visible_enrollments_round1(
    enrollments: list[EnrollmentRecord],
    include_future_deadlines: bool,
    cutoff: datetime,
) -> list[EnrollmentRecord]:
    visible_enrollments = []
    for enrollment in enrollments:
        if enrollment[2] == 1:
            # The flag bypasses the deadline restriction, not the active-status rule.
            if include_future_deadlines:
                visible_enrollments.append(enrollment)
            elif enrollment[3] <= cutoff:
                visible_enrollments.append(enrollment)
    return visible_enrollments


def is_active(enrollment: EnrollmentRecord) -> bool:
    return enrollment[2] == ACTIVE_STATUS


def filter_visible_enrollments(
    enrollments: list[EnrollmentRecord],
    include_future_deadlines: bool,
    cutoff: datetime,
) -> list[EnrollmentRecord]:
    return [
        enrollment
        for enrollment in enrollments
        if is_active(enrollment)
        and (include_future_deadlines or enrollment[3] <= cutoff)
    ]
