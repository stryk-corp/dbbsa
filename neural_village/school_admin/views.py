from django.db.models import Count, Q
from django.shortcuts import render

from neural_village.auth.decorators import role_required
from neural_village.core.models import Cohort, HardwareAsset, Student, WaitlistEntry


def _assigned_school(request):
    profile = getattr(request.user, 'profile', None)
    if profile and profile.role == 'school_admin':
        return profile.school

    instructor = getattr(request.user, 'instructor_profile', None)
    return instructor.school if instructor else None


@role_required('school_admin', 'instructor')
def dashboard(request):
    school = _assigned_school(request)
    cohorts = Cohort.objects.filter(school=school) if school else Cohort.objects.none()
    students = Student.objects.filter(school=school, is_active=True) if school else Student.objects.none()
    devices = HardwareAsset.objects.filter(school=school) if school else HardwareAsset.objects.none()
    context = {
        'welcome_name': request.user.first_name or request.user.username,
        'school_name': school.name if school else 'School access not configured',
        'school_setup_missing': school is None,
        'active_cohorts': cohorts.filter(status='active').count(),
        'active_students': students.count(),
        'hardware_online': devices.filter(is_online=True).count(),
        'cohorts': cohorts.annotate(
            active_students=Count('students', filter=Q(students__is_active=True), distinct=True)
        ).order_by('name')[:6],
    }
    return render(request, 'school_admin/dashboard.html', context)


@role_required('school_admin')
def cohorts(request):
    school = _assigned_school(request)
    cohort_list = Cohort.objects.none()
    if school:
        cohort_list = Cohort.objects.filter(school=school).select_related(
            'instructor'
        ).annotate(
            active_students=Count('students', filter=Q(students__is_active=True), distinct=True)
        ).order_by('name')
    return render(request, 'school_admin/cohorts.html', {
        'school_name': school.name if school else 'School access not configured',
        'school_setup_missing': school is None,
        'cohorts': cohort_list,
    })


@role_required('school_admin')
def hardware(request):
    school = _assigned_school(request)
    devices = HardwareAsset.objects.none()
    if school:
        devices = HardwareAsset.objects.filter(school=school).select_related('assigned_to').order_by('asset_type', 'serial_number')
    return render(request, 'school_admin/hardware.html', {
        'school_name': school.name if school else 'School access not configured',
        'school_setup_missing': school is None,
        'devices': devices,
    })


@role_required('school_admin')
def onboarding(request):
    school = _assigned_school(request)
    applications = WaitlistEntry.objects.none()
    if school:
        applications = WaitlistEntry.objects.filter(
            target_school=school,
            status__in=('PENDING', 'AWAITING_DETAILS'),
        ).order_by('-created_at')
    return render(request, 'school_admin/onboarding.html', {
        'school_name': school.name if school else 'School access not configured',
        'school_setup_missing': school is None,
        'applications': applications,
        'pending_applications': applications.count(),
    })
