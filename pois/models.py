from __future__ import annotations
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class PoI(models.Model):
    external_id = models.CharField(max_length=255, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    category = models.CharField(max_length=100, db_index=True)
    avg_rating = models.FloatField(null=True, blank=True, validators=[MinValueValidator(0.0), MaxValueValidator(5.0)])
    raw_ratings = models.JSONField(default=list, blank=True)
    description = models.TextField(blank=True, default='')
    source = models.CharField(max_length=20, blank=True, default='')


    class Meta:
        indexes = [
            models.Index(fields=['external_id']),
            models.Index(fields=['category']),
        ]
    ordering = ['id']


    def __str__(self) -> str:
        return f"{self.name} ({self.external_id})"  