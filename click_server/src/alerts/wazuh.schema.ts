import { z } from 'zod'

export const WazuhSchema = z.object({
    timestamp: z.union([z.string(), z.number()]),
    id: z.string().optional(),
    location: z.string().optional(),
    agent: z.object({
        id: z.union([z.string(), z.int()]),
        name: z.string(),
        ip: z.string().optional(),
    }),
    rule: z.object({
        id: z.union([z.string(), z.int()]),
        level: z.int(),
        mail: z.boolean().optional(),
        firedtimes: z.int().optional()
    }),
    manager: z.object({
        name: z.string()
    }),
    decoder: z.object({
        name: z.string()
    }),
    full_log: z.string().optional()
}).passthrough()
