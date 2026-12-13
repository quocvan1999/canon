export type InfinitePayload<T> = T & { pageIndex: number; pageSize: number };
export type DataRecord<T> = { data: T; totalRecord: number; message: string; statusCode: number };
export type InfiniteRecord<T> = DataRecord<T[]>;
