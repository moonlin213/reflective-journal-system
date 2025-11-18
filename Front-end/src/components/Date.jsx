
const MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
                     "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];

// Format date time string to "MMM DD, HH:MM:SS, YYYY"
export function formatDateTime(dateTimeString) {
	if (!dateTimeString) return "Not Submitted";

    // Transform UTC time to Australia/Sydney time
	const date = new Date(dateTimeString + "Z");
	if (isNaN(date)) return "Invalid Date";

	const options = {
		timeZone: "Australia/Sydney",
		year: "numeric",
		month: "short",
		day: "2-digit",
		hour: "2-digit",
		minute: "2-digit",
		second: "2-digit",
		hour12: false,
	};

	const formatted = new Intl.DateTimeFormat("en-US", options).format(date);

	const [month, day, year, time] = formatted
		.replace(",", "")
		.split(/ |, /);

	return `${day} ${month} ${year}, ${time}`;

}

// Format date string to "DD MMM YYYY"
export function formatDate(dateString) {
	if (!dateString) return "Not Available";

	const date = new Date(dateString);
	if (isNaN(date)) return "Invalid Date";

	const day = String(date.getDate()).padStart(2, "0");
	const month = date.toLocaleString("en-US", { month: "short" });
	const year = date.getFullYear();

	return `${day} ${month} ${year}`;
}