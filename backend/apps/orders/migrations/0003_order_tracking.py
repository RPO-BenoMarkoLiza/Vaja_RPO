import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


def add_events_to_existing_orders(apps, schema_editor):
    OrderStatusEvent = apps.get_model('orders', 'OrderStatusEvent')
    for order in apps.get_model('orders', 'Order').objects.all():
        OrderStatusEvent.objects.create(order=order, status='placed', created_at=order.created_at)
        if order.status == 'cancelled':
            OrderStatusEvent.objects.create(order=order, status='cancelled', created_at=order.cancelled_at)


class Migration(migrations.Migration):

    dependencies = [
        ('orders', '0002_payment'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.AlterField(
            model_name='order',
            name='status',
            field=models.CharField(choices=[('placed', 'Placed'), ('processing', 'Processing'), ('shipped', 'Shipped'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')], default='placed', max_length=12),
        ),
        migrations.CreateModel(
            name='OrderStatusEvent',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('status', models.CharField(choices=[('placed', 'Placed'), ('processing', 'Processing'), ('shipped', 'Shipped'), ('delivered', 'Delivered'), ('cancelled', 'Cancelled')], max_length=12)),
                ('created_at', models.DateTimeField(default=django.utils.timezone.now)),
                ('changed_by', models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='+', to=settings.AUTH_USER_MODEL)),
                ('order', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='history', to='orders.order')),
            ],
            options={
                'ordering': ['id'],
            },
        ),
        migrations.RunPython(add_events_to_existing_orders, migrations.RunPython.noop),
    ]
