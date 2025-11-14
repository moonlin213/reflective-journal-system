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

export default function Summary() {
	const [filters, setFilters] = useState({
		course: "All courses",
		startDate: "",
		endDate: "",
	})
	const [weekStart, setWeekStart] = useState("")
	const [mixOptions, setMixOptions] = useState({
		groupBy: "course",
		metric: "count",
	})

	const overviewData = {
		submit_count: 1234,
		on_time_rate: 0.81,
		supervisor_coverage_rate: 0.74,
		feedback_turnaround_median_hours: 26,
	}

	const summaryBg = pickColor("gray.50", "gray.900")
	const courseOptions = ["All courses", "OPTM8521", "OPTM8512/22"]

	const handleFiltersChange = (partial) => {
		setFilters((prev) => ({ ...prev, ...partial }))
	}

	const consultationMixOption = useMemo(
		() => ({
			tooltip: { trigger: "axis" },
			legend: { data: ["OPTM8521", "OPTM8512/22"] },
			grid: { left: "3%", right: "3%", bottom: "3%", containLabel: true },
			xAxis: {
				type: "category",
				data: ["Initial", "Follow-up", "Urgent", "External", "Lab"],
			},
			yAxis: { type: "value" },
			series: [
				{ name: "OPTM8521", type: "bar", data: [20, 40, 33, 12, 25], barWidth: 16 },
				{ name: "OPTM8512/22", type: "bar", data: [15, 28, 20, 30, 18], barWidth: 16 },
			],
		}),
		[]
	)

	const courseSummaryItems = [
		{
			course_code: "OPTM8521",
			submit_count: 640,
			on_time_rate: 0.78,
			supervisor_coverage_rate: 0.82,
			feedback_turnaround_median_hours: 18,
			pc_consult_types: [
				{ label: "FULL_DFE", count: 240, percentage: 0.38 },
				{ label: "VF_ONLY", count: 120, percentage: 0.19 },
			],
			cl_types: [{ label: "CL_INITIAL_AND_FIT", count: 80, percentage: 0.13 }],
			pc_special_techniques: [{ label: "OCT", count: 300, percentage: 0.47 }],
			pc_patient_conditions: [{ label: "Glaucoma", count: 150, percentage: 0.23 }],
			cl_lens_types: [{ label: "Spherical soft", count: 70, percentage: 0.11 }],
		},
		{
			course_code: "OPTM8512/22",
			submit_count: 420,
			on_time_rate: 0.86,
			supervisor_coverage_rate: 0.69,
			feedback_turnaround_median_hours: 30,
			pc_consult_types: [
				{ label: "FULL_NO_DFE", count: 200, percentage: 0.48 },
				{ label: "DFE_ONLY", count: 60, percentage: 0.14 },
			],
			cl_types: [
				{ label: "CL_AFTERCARE", count: 110, percentage: 0.26 },
				{ label: "CL_DELIVERY", count: 70, percentage: 0.17 },
			],
			pc_special_techniques: [{ label: "Funduscopy", count: 190, percentage: 0.45 }],
			pc_patient_conditions: [{ label: "Myopia", count: 160, percentage: 0.38 }],
			cl_lens_types: [{ label: "Advanced RGP", count: 55, percentage: 0.13 }],
		},
	]

	return (
		<PageLayout bg={summaryBg}>
			<Stack spacing={8}>
				<FiltersBar
					courseOptions={courseOptions}
					values={filters}
					onChange={handleFiltersChange}
					onApply={() => {
						/* placeholder for future data fetch */
						console.log("apply filters", { filters, mixOptions, weekStart })
					}}
					onReset={() => {
						setFilters({ course: "All courses", startDate: "", endDate: "" })
						setWeekStart("")
					}}
				/>

				<SimpleGrid columns={{ base: 1, xl: 2 }} spacing={6}>
					<Box borderRadius="xl" boxShadow="sm" p={6} bg={pickColor("white", "gray.900")}>
						<Flex justify="space-between" align={{ base: "flex-start", md: "center" }} gap={4} mb={6} flexDir={{ base: "column", md: "row" }}>
							<Heading size="sm">Overview metrics</Heading>
							<Box>
									<DateTextInput
										label="Week start (Monday)"
										value={weekStart}
										onChange={setWeekStart}
										containerProps={{ flex: "none", minW: "180px" }}
									/>
							</Box>
						</Flex>
						<SimpleGrid columns={{ base: 1, md: 2 }} spacing={4}>
							<StatCard label="Submit count" value={overviewData.submit_count} helper="demo data" />
							<StatCard
								label="On-time rate"
								value={`${Math.round(overviewData.on_time_rate * 100)}%`}
								helper="demo data"
							/>
							<StatCard
								label="Supervisor coverage"
								value={`${Math.round(overviewData.supervisor_coverage_rate * 100)}%`}
								helper="demo data"
							/>
							<StatCard
								label="Feedback turnaround (h)"
								value={overviewData.feedback_turnaround_median_hours}
								helper="demo data"
							/>
						</SimpleGrid>
					</Box>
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
				</SimpleGrid>

				<Box borderRadius="xl" boxShadow="sm" p={6} bg={pickColor("white", "gray.900")}>
					<Heading size="sm" mb={4}>
						Course summary
					</Heading>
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
								{courseSummaryItems.map((course) => (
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
						{courseSummaryItems.map((course) => (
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
