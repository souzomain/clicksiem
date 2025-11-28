import { NestFactory } from '@nestjs/core';
import { AppModule } from './app.module';
import { Logger, ValidationPipe } from '@nestjs/common';
import { WsAdapter } from '@nestjs/platform-ws';

async function bootstrap() {
    const app = await NestFactory.create(AppModule);
    const logger = new Logger('bootstrap')

    logger.log('Initializing click_server')

    logger.debug('Validation Pipe')
    app.useGlobalPipes(new ValidationPipe({
        transform: true,
        whitelist: true,
        forbidNonWhitelisted: true,
        skipMissingProperties: true
    }))

    logger.debug('Websocket Adapter')
    app.useWebSocketAdapter(new WsAdapter(app, {
        messageParser: (data) => {
            logger.debug(`New data: ${data}`)
            const {event, data: payload} = JSON.parse(data.toString())
            return { event, data: payload}
        }
    }))

    logger.debug('Will listen')
    logger.log('listening')
    await app.listen(process.env.PORT ?? 3000);
}

bootstrap();
