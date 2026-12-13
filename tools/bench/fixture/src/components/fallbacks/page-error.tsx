type Props = { breadcrumbLabel: string; title: string; onRetry?: () => void };

export const PageError = ({ title, onRetry }: Props) => <button onClick={onRetry}>{title}</button>;
