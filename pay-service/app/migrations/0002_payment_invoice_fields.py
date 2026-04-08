from django.db import migrations, models


def populate_invoice_fields(apps, schema_editor) -> None:
    """Populate invoice data for existing payments."""
    Payment = apps.get_model("app", "Payment")
    for payment in Payment.objects.all().iterator():
        payment.invoice_number = f"INV-{payment.order_id}-{payment.id:06d}"
        payment.invoice_status = "ISSUED"
        payment.invoice_issued_at = payment.created_at
        payment.save(
            update_fields=["invoice_number", "invoice_status", "invoice_issued_at"],
        )


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="payment",
            name="invoice_number",
            field=models.CharField(default="", max_length=64),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="payment",
            name="invoice_status",
            field=models.CharField(default="ISSUED", max_length=20),
        ),
        migrations.AddField(
            model_name="payment",
            name="invoice_issued_at",
            field=models.DateTimeField(auto_now_add=True, null=True),
        ),
        migrations.RunPython(populate_invoice_fields, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="payment",
            name="invoice_number",
            field=models.CharField(max_length=64, unique=True),
        ),
        migrations.AlterField(
            model_name="payment",
            name="invoice_issued_at",
            field=models.DateTimeField(auto_now_add=True),
        ),
    ]
