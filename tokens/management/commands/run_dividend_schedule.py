from django.core.management.base import BaseCommand, CommandError
from tokens.models import DividendSchedule


class Command(BaseCommand):
    help = "Запускает начисление по расписанию дивидендов (использует хранимую процедуру в Postgres при наличии)"

    def add_arguments(self, parser):
        parser.add_argument('schedule_id', type=int, help='ID записи DividendSchedule')

    def handle(self, *args, **options):
        schedule_id = options['schedule_id']
        try:
            schedule = DividendSchedule.objects.get(pk=schedule_id)
        except DividendSchedule.DoesNotExist as exc:
            raise CommandError(f'DividendSchedule {schedule_id} not found') from exc

        schedule.execute_schedule()
        self.stdout.write(self.style.SUCCESS(f'Dividends for schedule {schedule_id} processed (status={schedule.status})'))
