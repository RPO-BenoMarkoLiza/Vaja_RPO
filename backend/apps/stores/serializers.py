from rest_framework import serializers

from .models import Store


class StoreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Store
        fields = ('id', 'name', 'address', 'postal_code', 'city', 'phone', 'email',
                  'opening_hours', 'latitude', 'longitude')
