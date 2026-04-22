export default function PageHeader({ title, subtitle, center = false }) {
  return (
    <header className={`page-header${center ? " text-center mt-4" : ""}`}>
      <h2>{title}</h2>
      {subtitle && <p>{subtitle}</p>}
    </header>
  );
}
