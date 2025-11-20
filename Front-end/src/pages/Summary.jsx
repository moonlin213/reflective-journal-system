import { useEffect, useMemo, useRef, useState } from "react"
import {
	Box,
	Button,
	Flex,
	Heading,
	SimpleGrid,
	Stack,
	Text,
} from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import * as echarts from "echarts"
import axios from "axios"
import { useAuth } from "../contexts/AuthContext"

const pickColor = (lightValue, _darkValue) => lightValue

const formatDisplayDate = (value) => {
	if (!value) return ""
	const [year, month, day] = value.split("-")
	if (!year || !month || !day) return ""
	return `${day.padStart(2, "0")}/${month.padStart(2, "0")}/${year}`
}

const parseDisplayDate = (value) => {
	const cleaned = value.replace(/[^0-9/]/g, "")
	const segments = cleaned.split("/")
	if (segments.length !== 3) return null
	const [day, month, year] = segments
	if (
		day.length !== 2 ||
		month.length !== 2 ||
		year.length !== 4 ||
		Number.isNaN(Number(day)) ||
		Number.isNaN(Number(month)) ||
		Number.isNaN(Number(year))
	) {
		return null
	}
	const iso = `${year}-${month}-${day}`
	const date = new Date(iso)
	if (Number.isNaN(date.getTime())) return null
	return iso
}

const StatCard = ({ label, value, helper }) => (
	<Box
		bg={pickColor("white", "gray.800")}
		borderRadius="xl"
		boxShadow="sm"
		px={4}
		py={4}
		display="flex"
		flexDir="column"
		gap={2}
	>
		<Text fontSize="sm" color="gray.500">
			{label}
		</Text>
		<Heading size="md">{value}</Heading>
		<Text fontSize="xs" color="gray.500">
			{helper}
		</Text>
	</Box>
)

const ChartCard = ({ title, option, height = 280, extra }) => {
	const containerRef = useRef(null)
	const chartRef = useRef(null)
	const cardBg = pickColor("white", "gray.900")

	useEffect(() => {
		if (!containerRef.current) return
		if (!chartRef.current) {
			chartRef.current = echarts.init(containerRef.current)
		}
		chartRef.current.setOption(option)
		const handleResize = () => chartRef.current?.resize()
		window.addEventListener("resize", handleResize)

		return () => {
			window.removeEventListener("resize", handleResize)
			chartRef.current?.dispose()
			chartRef.current = null
		}
	}, [option])

	return (
		<Box bg={cardBg} borderRadius="xl" boxShadow="sm" p={6}>
			<Flex justify="space-between" align="center" mb={4}>
				<Heading size="sm">{title}</Heading>
				{extra || null}
			</Flex>
			<Box ref={containerRef} w="100%" h={height} />
		</Box>
	)
}

const DateTextInput = ({ label, value, onChange, containerProps }) => {
	const [text, setText] = useState(formatDisplayDate(value))

	useEffect(() => {
		setText(formatDisplayDate(value))
	}, [value])

	const handleBlur = () => {
		if (!text.trim()) {
			onChange("")
			setText("")
			return
		}
		const parsed = parseDisplayDate(text)
		if (parsed) {
			onChange(parsed)
		} else {
			setText(formatDisplayDate(value))
		}
	}

	return (
		<Box flex="1 1 160px" {...containerProps}>
			<Text fontSize="xs" color="gray.500" mb={1}>
				{label}
			</Text>
			<Box
				as="input"
				type="text"
				inputMode="numeric"
				pattern="\d{2}/\d{2}/\d{4}"
				placeholder="DD/MM/YYYY"
				value={text}
				onChange={(e) => setText(e.target.value)}
				onBlur={handleBlur}
				fontSize="sm"
				border="1px solid"
				borderColor={pickColor("gray.200", "gray.700")}
				borderRadius="md"
				px={3}
				py={2}
				w="100%"
				bg={pickColor("white", "gray.800")}
				color={pickColor("gray.800", "gray.100")}
			/>
		</Box>
	)
}

const FiltersBar = ({ courseOptions, values, onChange, onApply, onReset }) => {
	const filterBg = pickColor("white", "gray.900")
	return (
		<Flex
			bg={filterBg}
			borderRadius="xl"
			boxShadow="sm"
			p={4}
			align="flex-end"
			gap={4}
			flexWrap="wrap"
		>
			<Box flex="1 1 200px">
				<Text fontSize="xs" color="gray.500" mb={1}>
					Course
				</Text>
				<Box
					as="select"
					value={values.course}
					onChange={(e) => onChange({ course: e.target.value })}
					fontSize="sm"
					border="1px solid"
					borderColor={pickColor("gray.200", "gray.700")}
					borderRadius="md"
					px={3}
					py={2}
					w="100%"
					bg={pickColor("white", "gray.800")}
					color={pickColor("gray.800", "gray.100")}
				>
					{courseOptions.map((option) => (
						<option key={option} value={option}>
							{option}
						</option>
					))}
				</Box>
			</Box>
			<DateTextInput
				label="Start date"
				value={values.startDate}
				onChange={(date) => onChange({ startDate: date })}
			/>
			<DateTextInput
				label="End date"
				value={values.endDate}
				onChange={(date) => onChange({ endDate: date })}
			/>
			<Flex gap={2}>
				<Button size="sm" colorScheme="blue" onClick={onApply}>
					Apply
				</Button>
				<Button size="sm" variant="outline" onClick={onReset}>
					Reset
				</Button>
			</Flex>
		</Flex>
	)
}

const getDefaultDateRange = () => {
	const today = new Date()
	const endDate = today.toISOString().split("T")[0]
	const past = new Date(today)
	past.setDate(past.getDate() - 7)
	const startDate = past.toISOString().split("T")[0]
	return { startDate, endDate }
}

const initialFilterState = {
	course: "All courses",
	...getDefaultDateRange(),
}

export default function Summary() {
	const API_URL = import.meta.env.VITE_API_URL
	const { token } = useAuth()

	const [filters, setFilters] = useState(initialFilterState)
	const [appliedFilters, setAppliedFilters] = useState(initialFilterState)
	const [weekStart, setWeekStart] = useState("")
	const [mixOptions, setMixOptions] = useState({
		groupBy: "course",
		metric: "count",
	})

	const [overviewData, setOverviewData] = useState(null)
	const [overviewLoading, setOverviewLoading] = useState(false)
	const [overviewError, setOverviewError] = useState("")

	const [mixData, setMixData] = useState(null)
	const [mixLoading, setMixLoading] = useState(false)
	const [mixError, setMixError] = useState("")

	const [courseSummaryData, setCourseSummaryData] = useState([])
	const [courseSummaryLoading, setCourseSummaryLoading] = useState(false)
	const [courseSummaryError, setCourseSummaryError] = useState("")

	const summaryBg = pickColor("gray.50", "gray.900")
	const courseOptions = ["All courses", "OPTM8521", "OPTM8512/22"]

	const handleFiltersChange = (partial) => {
		setFilters((prev) => ({ ...prev, ...partial }))
	}

	const authHeaders = useMemo(() => {
		if (!token) return {}
		return { Authorization: `Bearer ${token}` }
	}, [token])

	const buildDateParams = (sourceFilters) => {
		const params = {}
		if (sourceFilters.startDate) params.from = sourceFilters.startDate
		if (sourceFilters.endDate) params.to = sourceFilters.endDate
		if (sourceFilters.course && sourceFilters.course !== "All courses") {
			params.course_code = sourceFilters.course
		}
		return params
	}

	const fetchOverview = async () => {
		if (!token) return
		setOverviewLoading(true)
		setOverviewError("")
		try {
			const params = {}
			if (weekStart) params.week_start = weekStart
			const response = await axios.get(`${API_URL}/analytics/overview`, {
				params,
				headers: authHeaders,
			})
			setOverviewData(response.data)
		} catch (error) {
			console.error("Failed to load overview metrics", error)
			setOverviewError("Failed to load overview metrics.")
		} finally {
			setOverviewLoading(false)
		}
	}

	const fetchConsultationMix = async () => {
		if (!token) return
		setMixLoading(true)
		setMixError("")
		try {
			const params = {
				...buildDateParams(appliedFilters),
				group_by: mixOptions.groupBy,
				metric: mixOptions.metric,
			}
			const response = await axios.get(`${API_URL}/analytics/consultation-mix`, {
				params,
				headers: authHeaders,
			})
			setMixData(response.data)
		} catch (error) {
			console.error("Failed to load consultation mix", error)
			setMixError("Failed to load consultation mix.")
		} finally {
			setMixLoading(false)
		}
	}

	const fetchCourseSummary = async () => {
		if (!token) return
		setCourseSummaryLoading(true)
		setCourseSummaryError("")
		try {
			const params = buildDateParams(appliedFilters)
			const response = await axios.get(`${API_URL}/analytics/course-summary`, {
				params,
				headers: authHeaders,
			})
			setCourseSummaryData(response.data?.items || [])
		} catch (error) {
			console.error("Failed to load course summary", error)
			setCourseSummaryError("Failed to load course summary.")
		} finally {
			setCourseSummaryLoading(false)
		}
	}

	useEffect(() => {
		fetchOverview()
	}, [token, weekStart])

	useEffect(() => {
		fetchConsultationMix()
		fetchCourseSummary()
	}, [token, appliedFilters, mixOptions])

	const consultationMixOption = useMemo(() => {
		if (!mixData?.series?.length) {
			return {
				title: { text: "No data" },
			}
		}

		const categoryMap = new Map()
		const addCategory = (item) => {
			const key = `${item.family}:${item.consultation_type_label}`
			if (!categoryMap.has(key)) {
				categoryMap.set(key, {
					label: `${item.consultation_type_label} (${item.family.toUpperCase()})`,
					key,
				})
			}
		}

		mixData.series.forEach((series) => {
			series.breakdown.forEach(addCategory)
		})

		const categories = Array.from(categoryMap.values())
		const datasets = mixData.series.map((series) => {
			const data = categories.map(() => 0)
			series.breakdown.forEach((item) => {
				const key = `${item.family}:${item.consultation_type_label}`
				const idx = categories.findIndex((c) => c.key === key)
				if (idx === -1) return
				const metricValue = mixOptions.metric === "percentage" ? item.percentage : item.count
				data[idx] = metricValue
			})
			return {
				name: series.course_code || "All courses",
				type: "bar",
				data,
				barWidth: 16,
			}
		})

		return {
			tooltip: { trigger: "axis" },
			legend: { data: datasets.map((d) => d.name) },
			grid: { left: "3%", right: "3%", bottom: "3%", containLabel: true },
			xAxis: { type: "category", data: categories.map((c) => c.label) },
			yAxis: { type: "value" },
			series: datasets,
		}
	}, [mixData, mixOptions])

	// Export all journals as CSV file
	const exportCSV = () => {
	axios
		.get(`${API_URL}/journals/export/csv`, {
		headers: {
			Authorization: `Bearer ${token}`,
		},
		responseType: "blob",
		})
		.then((res) => {
		const blob = new Blob([res.data], { type: "text/csv" });
		const url = window.URL.createObjectURL(blob);

		const a = document.createElement("a");
		a.href = url;
		a.download = "journals.csv";
		a.click();

		window.URL.revokeObjectURL(url);
		})
		.catch((err) => console.error("Failed to export CSV:", err));
	};


	return (
		<PageLayout bg={summaryBg}>
			<Stack spacing={8}>
				<FiltersBar
					courseOptions={courseOptions}
					values={filters}
					onChange={handleFiltersChange}
				onApply={() => setAppliedFilters(filters)}
				onReset={() => {
					const resetState = {
						course: "All courses",
						...getDefaultDateRange(),
					}
					setFilters(resetState)
					setAppliedFilters(resetState)
					setWeekStart("")
				}}
				/>

				<SimpleGrid columns={{ base: 1, xl: 2 }} spacing={6}>
					<Box borderRadius="xl" boxShadow="sm" p={6} bg={pickColor("white", "gray.900")}>
						<Flex justify="space-between" align={{ base: "flex-start", md: "center" }} gap={4} mb={6} flexDir={{ base: "column", md: "row" }}>
							<Heading size="sm">Overview metrics</Heading>
							<DateTextInput
								label="Week start (Monday)"
								value={weekStart}
								onChange={setWeekStart}
								containerProps={{ flex: "none", minW: "180px" }}
							/>
						</Flex>
						{overviewError && (
							<Text color="red.500" fontSize="sm" mb={4}>
								{overviewError}
							</Text>
						)}
						{overviewLoading ? (
							<Text color="gray.500">Loading overview metrics...</Text>
						) : overviewData?.overall ? (
							<SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
								<StatCard label="Submit count" value={overviewData.overall.submit_count} helper="overall" />
								<StatCard
									label="On-time rate"
									value={`${Math.round((overviewData.overall.on_time_rate || 0) * 100)}%`}
									helper="overall"
								/>
								<StatCard
									label="Supervisor coverage"
									value={`${Math.round((overviewData.overall.supervisor_coverage_rate || 0) * 100)}%`}
									helper="overall"
								/>
								<StatCard
									label="Feedback turnaround (h)"
									value={overviewData.overall.feedback_turnaround_median_hours ?? "—"}
									helper="overall"
								/>
								{overviewData.weekly && (
									<>
										<StatCard
											label="Weekly submit count"
											value={overviewData.weekly.submit_count}
											helper="selected week"
										/>
										<StatCard
											label="Weekly on-time rate"
											value={`${Math.round((overviewData.weekly.on_time_rate || 0) * 100)}%`}
											helper="selected week"
										/>
									</>
								)}
							</SimpleGrid>
						) : (
							<Text color="gray.500">No overview data.</Text>
						)}
					</Box>
					{mixLoading ? (
						<Box borderRadius="xl" boxShadow="sm" p={6} bg={pickColor("white", "gray.900")}>
							<Text color="gray.500">Loading consultation mix...</Text>
						</Box>
					) : (
						<ChartCard
							title="Consultation mix"
							option={consultationMixOption}
							extra={
								<Flex gap={3} flexWrap="wrap" justify="flex-end">
									<Box>
										<Text fontSize="xs" color="gray.500">
											Group by
										</Text>
										<Box
											as="select"
											value={mixOptions.groupBy}
											onChange={(e) => setMixOptions((prev) => ({ ...prev, groupBy: e.target.value }))}
											fontSize="sm"
											border="1px solid"
											borderColor={pickColor("gray.200", "gray.700")}
											borderRadius="md"
											px={2}
											py={1}
										>
											<option value="course">course</option>
											<option value="none">none</option>
										</Box>
									</Box>
									<Box>
										<Text fontSize="xs" color="gray.500">
											Metric
										</Text>
										<Box
											as="select"
											value={mixOptions.metric}
											onChange={(e) => setMixOptions((prev) => ({ ...prev, metric: e.target.value }))}
											fontSize="sm"
											border="1px solid"
											borderColor={pickColor("gray.200", "gray.700")}
											borderRadius="md"
											px={2}
											py={1}
										>
											<option value="count">count</option>
											<option value="percentage">percentage</option>
										</Box>
									</Box>
								</Flex>
							}
						/>
					)}
				</SimpleGrid>

				<Box borderRadius="xl" boxShadow="sm" p={6} bg={pickColor("white", "gray.900")}>
					<Flex align="flex-end" justify="space-between">
						<Heading size="sm" mb={4}>
							Course summary
						</Heading>
						<Button size="sm" colorScheme="blue" onClick={exportCSV}>
							Export journals to CSV
						</Button>
					</Flex>
					<Box h="10px" />
					<Box overflowX="auto">
						<Box as="table" w="100%" borderCollapse="collapse">
							<Box as="thead" bg={pickColor("gray.50", "gray.800")}>
								<Box as="tr">
									{["Course", "Submit count", "On-time %", "Supervisor coverage %", "Median hours"].map((header) => (
										<Box
											as="th"
											key={header}
											textAlign="left"
											px={4}
											py={3}
											fontSize="sm"
											borderBottom={`1px solid ${pickColor("gray.100", "gray.700")}`}
										>
											{header}
										</Box>
									))}
								</Box>
							</Box>
							<Box as="tbody">
								{courseSummaryData.map((course) => (
									<Box
										as="tr"
										key={course.course_code}
										borderBottom={`1px solid ${pickColor("gray.100", "gray.700")}`}
									>
										<Box as="td" px={4} py={3} fontWeight="semibold">
											{course.course_code}
										</Box>
										<Box as="td" px={4} py={3}>
											{course.submit_count}
										</Box>
										<Box as="td" px={4} py={3}>
											{Math.round(course.on_time_rate * 100)}%
										</Box>
										<Box as="td" px={4} py={3}>
											{Math.round(course.supervisor_coverage_rate * 100)}%
										</Box>
										<Box as="td" px={4} py={3}>
											{course.feedback_turnaround_median_hours}h
										</Box>
									</Box>
								))}
							</Box>
						</Box>
					</Box>

					<SimpleGrid columns={{ base: 1, md: 2 }} spacing={6} mt={6}>
						{courseSummaryData.map((course) => (
							<Box key={`${course.course_code}-exposure`} borderWidth="1px" borderRadius="lg" p={4}>
								<Heading size="sm" mb={3}>
									Exposure snapshot – {course.course_code}
								</Heading>
								{[
									["PC consult types", course.pc_consult_types],
									["CL types", course.cl_types],
									["PC special techniques", course.pc_special_techniques],
									["PC patient conditions", course.pc_patient_conditions],
									["CL lens types", course.cl_lens_types],
								].map(([label, items]) => (
									<Box key={label} mb={3}>
										<Text fontSize="xs" textTransform="uppercase" color="gray.500">
											{label}
										</Text>
										{items && items.length > 0 ? (
											items.map((entry) => (
												<Flex key={entry.label} justify="space-between" fontSize="sm">
													<Text>{entry.label}</Text>
													<Text>{Math.round(entry.percentage * 100)}%</Text>
												</Flex>
											))
										) : (
											<Text fontSize="sm" color="gray.500">
												No data
											</Text>
										)}
									</Box>
								))}
							</Box>
						))}
					</SimpleGrid>
				</Box>
			</Stack>
		</PageLayout>
	)
}
