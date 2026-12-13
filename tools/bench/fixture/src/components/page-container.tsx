import type { ReactNode } from "react";

type Props = { children?: ReactNode };
type HeaderProps = { breadcrumb?: { label: string }[]; right?: ReactNode };

export default function PageContainer({ children }: Props) {
  return <div>{children}</div>;
}

PageContainer.Header = ({ right }: HeaderProps) => <header>{right}</header>;
PageContainer.Content = ({ children }: Props) => <main>{children}</main>;
PageContainer.Footer = ({ children }: Props) => <footer>{children}</footer>;
