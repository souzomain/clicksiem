import { Injectable, Logger } from "@nestjs/common";
import { ConnectedSocket, MessageBody, OnGatewayConnection, OnGatewayDisconnect, SubscribeMessage, WebSocketGateway, WebSocketServer } from "@nestjs/websockets";
import { IncomingMessage } from "http";
import { WebSocket, Server } from 'ws'
import { WazuhSchema } from "./wazuh.schema";

@Injectable()
@WebSocketGateway({ path: '/ws' })
export class AlertsGateway implements OnGatewayConnection, OnGatewayDisconnect {

    private logger = new Logger(AlertsGateway.name)

    @WebSocketServer()
    server: Server
    constructor() { }

    private getRemoteAddress(req: IncomingMessage): string {
        if (req.socket.remoteAddress) {
            return req.socket.remoteAddress
        }
        return 'None'
    }

    async handleDisconnect(client: WebSocket) {
        this.logger.log(`Disconnection`)
    }

    async handleConnection(client: WebSocket, req: IncomingMessage) {
        const ip = this.getRemoteAddress(req)
        this.logger.log(`New connection: ${ip}`)
    }

    @SubscribeMessage('alerts')
    async AlertHandle(@MessageBody() alerts: any[], @ConnectedSocket() client: WebSocket) {
        this.logger.debug(`New wazuh alerts received: ${alerts.length}`)

        for (const alert of alerts){
            this.logger.debug(`New wazuh alert ${JSON.stringify(alert, null, 2)}`)
            const res = await WazuhSchema.safeParseAsync(alert)
            if (!res.success) {
                this.logger.error(`Invalid Alert Schema: ${res.error}`);
                continue
            }
            this.logger.debug(`Valid Wazuh Schema: ${JSON.stringify(alert, null, 2)}`)
        }

    }
}
