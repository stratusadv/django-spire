from __future__ import annotations

from typing import TYPE_CHECKING

from django import forms
from django.urls import reverse
from django_glue import Glue, GlueResponse
from django_glue.message import GlueMessage

from django_spire.history.activity.utils import log_child_creation
from django_spire.metric.domain import models as domain_models
from django_spire.metric.visual import models
from django_spire.metric.visual.choices import VisualConditionOperatorChoices
from django_spire.metric.visual.constants import DISPLAY_UNIT_COUNT_MAX, DISPLAY_UNIT_COUNT_MIN

if TYPE_CHECKING:
    from django.http import HttpRequest
    from typing import ClassVar


class VisualModelForm(forms.ModelForm):
    display_unit_count = forms.IntegerField(
        required=False,
        label='Display units',
        help_text=(
            'How many recent units the charts display. '
            'Default: 8 days, 12 weeks, or 13 months, based on the interval of the statistic.'
        ),
        min_value=DISPLAY_UNIT_COUNT_MIN,
        max_value=DISPLAY_UNIT_COUNT_MAX,
        widget=forms.NumberInput(
            attrs={'min': DISPLAY_UNIT_COUNT_MIN, 'max': DISPLAY_UNIT_COUNT_MAX}
        ),
    )

    @Glue.attr(required_access=Glue.Access.CHANGE)
    def save_model_obj(self, _request: HttpRequest) -> GlueResponse:
        if self.is_valid():
            visual, _ = self.instance.services.save_model_obj(**self.cleaned_data)

            return GlueResponse(
                redirect={
                    'url': reverse(
                        'django_spire:metric:visual:page:detail', kwargs={'pk': visual.pk}
                    )
                }
            )

        return GlueResponse(messages=[GlueMessage.error('Invalid Fields')])

    @Glue.attr(required_access=Glue.Access.CHANGE)
    def statistic_choices(self) -> list[dict]:
        statistics = (
            domain_models.Statistic.objects.not_deleted()
            .select_related('group__domain')
            .order_by('group__domain__name', 'group__name', 'name')
        )

        return [
            {'value': statistic.id,
             'label': f'{statistic.group.domain.name} > {statistic.group.domain.sub_domain_name} > {statistic.group.name} > {statistic.name}'}
            for statistic in statistics
        ]

    class Meta:
        model = models.Visual
        fields = ['name', 'description', 'statistic', 'kind', 'display_unit_count']
        exclude: ClassVar = []


class VisualConditionModelForm(forms.ModelForm):
    @Glue.attr(required_access=Glue.Access.CHANGE)
    def save_model_obj(self, _request: HttpRequest) -> GlueResponse:
        if self.is_valid():
            condition, created = self.instance.services.save_model_obj(**self.cleaned_data)

            if created:
                log_child_creation(condition.visual, condition)

            return GlueResponse(
                redirect={
                    'url': reverse(
                        'django_spire:metric:visual:page:detail',
                        kwargs={'pk': condition.visual_id},
                    )
                }
            )

        return GlueResponse(messages=[GlueMessage.error('Invalid Fields')])

    def clean(self) -> dict:
        cleaned_data = super().clean()

        operator = cleaned_data.get('operator')
        tolerance = cleaned_data.get('tolerance')

        if operator == VisualConditionOperatorChoices.BETWEEN and (
                tolerance is None or tolerance == 0
        ):
            self.add_error('tolerance', 'Tolerance is required for "At or Near Target".')

        return cleaned_data

    class Meta:
        model = models.VisualCondition
        fields = ['visual', 'state', 'operator', 'target', 'tolerance', 'order']
        exclude: ClassVar = []
        widgets = {
            'target': forms.NumberInput(attrs={'step': '0.0001'}),
            'tolerance': forms.NumberInput(attrs={'step': '0.0001'}),
        }


class VisualReferenceModelForm(forms.ModelForm):
    @Glue.attr(required_access=Glue.Access.CHANGE)
    def save_model_obj(self, _request: HttpRequest) -> GlueResponse:
        if self.is_valid():
            reference_obj, created = self.instance.services.save_model_obj(**self.cleaned_data)

            if created:
                log_child_creation(reference_obj.visual, reference_obj)

            return GlueResponse(
                redirect={
                    'url': reverse(
                        'django_spire:metric:visual:page:detail',
                        kwargs={'pk': reference_obj.visual_id},
                    )
                }
            )

        return GlueResponse(messages=[GlueMessage.error('Invalid Fields')])

    def clean(self) -> dict:
        cleaned_data = super().clean()

        pattern = cleaned_data.get('reference', '')
        statistic = self.instance.visual.statistic if self.instance.visual_id else None

        if (
                statistic
                and statistic.values.exists()
                and not statistic.values.for_reference_pattern(pattern).exists()
        ):
            self.add_error(
                'reference',
                'That reference pattern does not match any values for the selected statistic.',
            )

        if self.instance.visual_id:
            duplicate = (
                self.instance.visual.references.exclude(pk=self.instance.pk)
                .filter(reference=pattern)
                .exists()
            )
            if duplicate:
                self.add_error('reference', 'This reference is already added to the visual.')

        return cleaned_data

    class Meta:
        model = models.VisualReference
        fields = ['visual', 'reference', 'label', 'order']
        exclude: ClassVar = []


class VisualRegionModelForm(forms.ModelForm):
    @Glue.attr(required_access=Glue.Access.CHANGE)
    def save_model_obj(self, _request: HttpRequest) -> GlueResponse:
        if self.is_valid():
            region, _ = self.instance.services.save_model_obj(**self.cleaned_data)

            if region.visual_id:
                redirect_url = reverse(
                    'django_spire:metric:visual:page:detail', kwargs={'pk': region.visual_id}
                )
            else:
                redirect_url = reverse('django_spire:metric:visual:page:list')

            return GlueResponse(redirect={'url': redirect_url})

        return GlueResponse(messages=[GlueMessage.error('Invalid Fields')])

    class Meta:
        model = models.VisualRegion
        fields = ['title', 'is_live_updated']
        exclude: ClassVar = []
