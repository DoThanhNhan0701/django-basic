from django.contrib import admin
from django.db.models import Count
from django.contrib.auth.models import Permission
from django.template.response import TemplateResponse
from django.utils.html import mark_safe
from django import forms
from .models import Category, Course, Lesson, User
from ckeditor_uploader.widgets import CKEditorUploadingWidget
from django.urls import path

class LessonForm(forms.ModelForm):
    content = forms.CharField(widget=CKEditorUploadingWidget)

    class Meta:
        model = Lesson
        fields = '__all__'

class LessonTagInline(admin.TabularInline):
    model = Lesson.tags.through


class LessonAdmin(admin.ModelAdmin):
    form = LessonForm
    list_display = ["id", "subject", "created_date", "active", "course"]
    search_fields = ['subject', 'created_date', 'course__subject']
    list_filter = ["subject", "course__subject"]
    readonly_fields = ['avatar']
    inlines = (LessonTagInline, )

    @staticmethod
    def avatar(lesson):
        return mark_safe('''
            <img src='/static/{img_url}' alt='{alt}' width="120px" />
        '''.format(img_url = lesson.image.name, alt=lesson.subject))


class LessonInline(admin.StackedInline):
    model = Lesson
    pk_name = "course"

class CourseAdmin(admin.ModelAdmin):
    inlines = [LessonInline]

class CourseAppAdminSite(admin.AdminSite):
    site_header = "ECourses"
    site_title = "ECourses"
    index_title = "ECourses"

    def get_urls(self):
        return [
            path('course-stats/', self.course_stats)
        ] + super().get_urls()

    @staticmethod
    def course_stats(request):
        course_count = Course.objects.count()
        stats = Course.objects.annotate(lesson_count=Count('lessons')).values('id', 'subject', 'lesson_count')
        return TemplateResponse(request, 'admin/course-stats.html', {
            'course_count': course_count,
            'stats': stats,
        })

admin_site = CourseAppAdminSite('mycourse')
# Register your models here.
admin.site.register(Category)
admin.site.register(Course, CourseAdmin)
admin.site.register(Lesson, LessonAdmin)
admin.site.register(User)
admin.site.register(Permission)

# admin_site.register(Category)
# admin_site.register(Course, CourseAdmin)
# admin_site.register(Lesson, LessonAdmin)
