export const buildPaginationQuery = (page: number, size: number, currentSize: number) => ({
  pageIndex: size !== currentSize || page === 1 ? undefined : page,
  pageSize: size,
});
