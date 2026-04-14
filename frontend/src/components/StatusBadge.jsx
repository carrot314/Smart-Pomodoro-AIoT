export default function StatusBadge({ online, children }) {
  return (
    <span className={`badge ${online ? "badge-green bg-green" : "badge-gray bg-gray"}`}>
      {children || (online ? "已連線" : "未連線")}
    </span>
  );
}
