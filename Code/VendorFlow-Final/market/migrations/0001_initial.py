from django.conf import settings
from django.db import migrations, models
from django.core.validators import MinValueValidator, MaxValueValidator
from decimal import Decimal

class Migration(migrations.Migration):
    initial = True
    dependencies = [migrations.swappable_dependency(settings.AUTH_USER_MODEL)]
    operations = [
        migrations.CreateModel(name='Profile',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('user', models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='profile')),
            ('role', models.CharField(max_length=12, choices=[(x, x.title()) for x in ('customer', 'vendor', 'delivery')], default='customer')),
            ('balance', models.DecimalField(max_digits=12, decimal_places=2, default=0))
        ],options={}),
        migrations.CreateModel(name='Store',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('owner', models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='store')),
            ('name', models.CharField(max_length=100)),
            ('category', models.CharField(max_length=12, choices=[('grocery', 'Grocery'), ('pharmacy', 'Pharmacy')])),
            ('approved', models.BooleanField(default=False)),
            ('latitude', models.FloatField(validators=[MinValueValidator(-90), MaxValueValidator(90)])),
            ('longitude', models.FloatField(validators=[MinValueValidator(-180), MaxValueValidator(180)])),
            ('reliability', models.FloatField(default=3, validators=[MinValueValidator(0), MaxValueValidator(5)]))
        ],options={}),
        migrations.CreateModel(name='Product',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('name', models.CharField(max_length=100, unique=True)),
            ('category', models.CharField(max_length=12, choices=[('grocery', 'Grocery'), ('pharmacy', 'Pharmacy')])),
            ('unit', models.CharField(max_length=50, default='1 pack')),
            ('icon', models.CharField(max_length=20, default='📦')),
            ('prescription', models.BooleanField(default=False))
        ],options={}),
        migrations.CreateModel(name='Stock',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('store', models.ForeignKey('market.store', on_delete=models.PROTECT, related_name='stock')),
            ('product', models.ForeignKey('market.product', on_delete=models.PROTECT)),
            ('price', models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0.01'))])),
            ('quantity', models.PositiveIntegerField(default=0))
        ],options={'constraints': [models.UniqueConstraint(fields=['store', 'product'], name='unique_listing')]}),
        migrations.CreateModel(name='Order',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('customer', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='orders')),
            ('store', models.ForeignKey('market.store', on_delete=models.PROTECT, related_name='orders')),
            ('courier', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, null=True, blank=True, related_name='deliveries')),
            ('status', models.CharField(max_length=24, choices=[(x, x.replace('_', ' ').title()) for x in ('placed', 'confirmed', 'out_for_delivery', 'delivered', 'cancelled')], default='placed')),
            ('total', models.DecimalField(max_digits=12, decimal_places=2)),
            ('payment', models.CharField(max_length=10, default='cod')),
            ('address', models.CharField(max_length=240)),
            ('latitude', models.FloatField()),
            ('longitude', models.FloatField()),
            ('score', models.FloatField()),
            ('distance', models.FloatField()),
            ('candidates', models.JSONField(default=list)),
            ('rx_status', models.CharField(max_length=12, default='not_required')),
            ('rx_file', models.BinaryField(null=True, blank=True, editable=False)),
            ('rx_type', models.CharField(max_length=40, blank=True)),
            ('created', models.DateTimeField(auto_now_add=True)),
            ('confirmed', models.DateTimeField(null=True, blank=True)),
            ('delivered', models.DateTimeField(null=True, blank=True))
        ],options={'ordering': ['-created']}),
        migrations.CreateModel(name='Line',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('order', models.ForeignKey('market.order', on_delete=models.CASCADE, related_name='lines')),
            ('stock', models.ForeignKey('market.stock', on_delete=models.PROTECT)),
            ('quantity', models.PositiveIntegerField()),
            ('price', models.DecimalField(max_digits=10, decimal_places=2))
        ],options={}),
        migrations.CreateModel(name='Event',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('order', models.ForeignKey('market.order', on_delete=models.CASCADE, related_name='events', null=True, blank=True)),
            ('actor', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)),
            ('message', models.CharField(max_length=240)),
            ('created', models.DateTimeField(auto_now_add=True))
        ],options={'ordering': ['-created']}),
        migrations.CreateModel(name='Ledger',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('user', models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name='ledger')),
            ('amount', models.DecimalField(max_digits=12, decimal_places=2)),
            ('reason', models.CharField(max_length=100)),
            ('order', models.ForeignKey('market.order', on_delete=models.PROTECT, null=True, blank=True)),
            ('created', models.DateTimeField(auto_now_add=True))
        ],options={}),
        migrations.CreateModel(name='Review',fields=[
            ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
            ('order', models.OneToOneField('market.order', on_delete=models.CASCADE)),
            ('rating', models.PositiveSmallIntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])),
            ('comment', models.CharField(max_length=240, blank=True))
        ],options={}),
    ]
