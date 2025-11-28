import { Module } from '@nestjs/common';
import { AlertsGateway } from './alerts.gateway';

@Module({
    imports: [],
    controllers: [],
    providers: [AlertsGateway],
    exports: [AlertsGateway]
})
export class AlertsModule { }
