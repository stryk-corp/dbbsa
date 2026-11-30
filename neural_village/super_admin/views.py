from django.contrib.auth.models import Group, User
from django.shortcuts import render
from django.urls import reverse

from neural_village.auth.decorators import role_required
from neural_village.core.models import (
    AttendanceRecord,
    AttendanceSession,
    CBT_Question,
    CBT_Quiz,
    CBT_Session,
    Cohort,
    HardwareAsset,
    Instructor,
    Invoice,
    Lab_Project,
    Lab_Submission,
    Module,
    NavigationEvent,
    Parent,
    School,
    Student,
    TransactionWebhookLog,
    User_Profile,
    WaitlistEntry,
)


def _management_item(model, title, description, count=None):
    model_name = model._meta.model_name
    app_label = model._meta.app_label
    return {
        'title': title,
        'description': description,
        'count': count,
        'list_url': reverse(f'admin:{app_label}_{model_name}_changelist'),
        'add_url': reverse(f'admin:{app_label}_{model_name}_add'),
    }


@role_required('super_admin')
def dashboard(request):
    pending_applications = WaitlistEntry.objects.filter(
        status__in=('PENDING', 'AWAITING_DETAILS')
    ).count()

    management_sections = [
        {
            'title': 'Applications & schools',
            'description': 'Review applications, onboard partner schools, and organize cohorts.',
            'items': [
                _management_item(WaitlistEntry, 'Applications', 'Review and approve student or parent applications.', pending_applications),
                _management_item(School, 'Partner schools', 'Manage school details, capacity, and operational status.', School.objects.count()),
                _management_item(Cohort, 'Cohorts', 'Assign instructors and published modules to student cohorts.', Cohort.objects.count()),
            ],
        },
        {
            'title': 'People & learning',
            'description': 'Manage accounts, learning content, assessments, and classroom activity.',
            'items': [
                _management_item(Student, 'Students', 'Review student records, schools, tracks, and cohort enrollment.', Student.objects.count()),
                _management_item(Instructor, 'Instructors', 'Manage instructor accounts and school assignments.', Instructor.objects.count()),
                _management_item(Parent, 'Parents / guardians', 'Manage guardian accounts and linked students.', Parent.objects.count()),
                _management_item(Module, 'Modules', 'Create and publish learning modules for cohort assignment.', Module.objects.count()),
                _management_item(CBT_Quiz, 'Quizzes', 'Create assessments and manage quiz publication.', CBT_Quiz.objects.count()),
                _management_item(CBT_Question, 'Quiz questions', 'Manage questions attached to assessments.', CBT_Question.objects.count()),
                _management_item(CBT_Session, 'Quiz attempts', 'Review student assessment attempts and results.', CBT_Session.objects.count()),
                _management_item(Lab_Project, 'Lab projects', 'Create project work linked to learning modules.', Lab_Project.objects.count()),
                _management_item(Lab_Submission, 'Project submissions', 'Review and grade student project submissions.', Lab_Submission.objects.count()),
                _management_item(AttendanceSession, 'Attendance sessions', 'Manage class attendance sessions and records.', AttendanceSession.objects.count()),
                _management_item(AttendanceRecord, 'Attendance records', 'Review attendance recorded for individual students.', AttendanceRecord.objects.count()),
            ],
        },
        {
            'title': 'Operations, finance & access',
            'description': 'Track hardware, payments, user access, and platform activity.',
            'items': [
                _management_item(HardwareAsset, 'Hardware inventory', 'Track school devices, assignments, and connection status.', HardwareAsset.objects.count()),
                _management_item(Invoice, 'Invoices', 'Review application and student payment records.', Invoice.objects.count()),
                _management_item(TransactionWebhookLog, 'Payment events', 'Inspect payment gateway event records.', TransactionWebhookLog.objects.count()),
                _management_item(User, 'User accounts', 'Manage authentication accounts and staff permissions.', User.objects.count()),
                _management_item(Group, 'Permission groups', 'Manage Django permission groups.', Group.objects.count()),
                _management_item(User_Profile, 'Roles & school access', 'Assign roles and link school administrators to their school.', User_Profile.objects.count()),
                _management_item(NavigationEvent, 'Activity log', 'Review recorded portal activity.', NavigationEvent.objects.count()),
            ],
        },
    ]

    context = {
        'welcome_name': request.user.first_name or request.user.username,
        'admin_url': reverse('admin:index'),
        'stats': [
            {'label': 'Active schools', 'value': School.objects.filter(is_active=True).count()},
            {'label': 'Active students', 'value': Student.objects.filter(is_active=True).count()},
            {'label': 'Active cohorts', 'value': Cohort.objects.filter(status='active').count()},
            {'label': 'Applications to review', 'value': pending_applications},
        ],
        'management_sections': management_sections,
    }
    return render(request, 'super_admin/dashboard.html', context)
