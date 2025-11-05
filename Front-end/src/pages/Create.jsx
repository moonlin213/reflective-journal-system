import { useState, useRef, useEffect } from "react"
import {
	Heading,
	Field,
	HStack,
	NativeSelect,
	Input,
	Checkbox,
	Textarea,
	CheckboxGroup,
	SimpleGrid,
	Text,
	Flex,
} from "@chakra-ui/react"
import DatePicker from "react-date-picker"
import TimePicker from "react-time-picker"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"
import { FaMicrophone, FaStop } from "react-icons/fa"
import { useData } from "../contexts/DataContext"
import { CourseFormMap } from "../constants/Courses"

export default function Create() {
	const competencyOptions = [
		"History Taking",
		"Entrance Test",
		"Refraction",
		"BV & Accommodation",
		"Anterior Eye",
		"Posterior Eye",
		"Intraocular Pressure",
		"Perimetry",
		"Ocular Imaging",
		"Case Analysis",
		"Plan of Action",
		"Dispensing Advice",
		"Time Management",
		"Professionalism",
		"None",
	]

	const { courses } = useData()
	const coursesGroupLabels = {
		primaryCare: "OPTM8512/8522",
		contactLens: "OPTM8521",
	}
	const primaryCareCourses = courses.filter((c) => CourseFormMap[c.code] === "primaryCare")
	const contactLensCourses = courses.filter((c) => CourseFormMap[c.code] === "contactLens")
	const [course, setCourse] = useState(primaryCareCourses[0].code)

	const [date, setDate] = useState(new Date())
	const [time, setTime] = useState("09:00")

	const [type, setType] = useState("")
	const [otherText, setOtherText] = useState("")

	const [recording, setRecording] = useState(false)
	const [audioURL, setAudioURL] = useState(null)
	const mediaRecorderRef = useRef(null)
	const chunksRef = useRef([])

	const handleChange = (e) => {
		const value = e.target.value
		setType(value)
		if (value !== "7") {
			setOtherText("")
		}
	}

	const startRecording = async () => {
		const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
		const mediaRecorder = new MediaRecorder(stream)
		mediaRecorderRef.current = mediaRecorder
		chunksRef.current = []

		mediaRecorder.ondataavailable = (e) => chunksRef.current.push(e.data)
		mediaRecorder.onstop = () => {
			const blob = new Blob(chunksRef.current, { type: "audio/webm" })
			setAudioURL(URL.createObjectURL(blob))
		}

		mediaRecorder.start()
		setRecording(true)
	}

	const stopRecording = () => {
		mediaRecorderRef.current.stop()
		setRecording(false)
	}

	const handleSubmit = () => {
		alert("Form submitted!")
	}

	useEffect(() => {
		return
	}, [course])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Create Your Journal
			</Heading>
			<HStack spacing={4}>
				<MyButton
					variant={CourseFormMap[course] === "primaryCare" ? "solid" : "outline"}
					onClick={() => setCourse(primaryCareCourses[0].code)}
				>
					{coursesGroupLabels.primaryCare}
				</MyButton>
				<MyButton
					variant={CourseFormMap[course] === "contactLens" ? "solid" : "outline"}
					onClick={() => setCourse(contactLensCourses[0].code)}
				>
					{coursesGroupLabels.contactLens}
				</MyButton>
			</HStack>
			<Field.Root my={2} colorPalette="gray.950">
				<HStack>
					<Field.Label color="gray.950">Consultation Date</Field.Label>
					<DatePicker onChange={setDate} value={date} format="dd-MM-yyyy" clearIcon={null} />
					<TimePicker onChange={setTime} value={time} clearIcon={null} disableClock={true} />
				</HStack>
				<Field.HelperText color="gray.950">Select the date of your consultation.</Field.HelperText>
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<HStack>
					<Field.Label color="gray.950" w="150px">
						Patient ID Number
					</Field.Label>
					<Input placeholder="Enter patient ID number" />
				</HStack>
			</Field.Root>
			{CourseFormMap[course] === "primaryCare" && (
				<>
					<Field.Root my={2} colorPalette="gray.950">
						<HStack>
							<Field.Label color="gray.950" w="150px">
								Consulation Type
							</Field.Label>
							<NativeSelect.Root>
								<NativeSelect.Field value={type} onChange={handleChange} placeholder="Select consultation type">
									<option value="1">Laser screening</option>
									<option value="2">Full Dilated</option>
									<option value="3">Full Undilated</option>
									<option value="4">DFE</option>
									<option value="5">VF</option>
									<option value="6">DFE & VF</option>
									<option value="7">Other</option>
								</NativeSelect.Field>
								<NativeSelect.Indicator />
							</NativeSelect.Root>
						</HStack>
					</Field.Root>
					{type === "7" && (
						<Field.Root my={2} colorPalette="gray.950">
							<HStack>
								<Field.Label w="60" color="gray.950">
									Please specify
								</Field.Label>
								<Input
									value={otherText}
									onChange={(e) => setOtherText(e.target.value)}
									placeholder="Specify other consultation type"
								/>
							</HStack>
						</Field.Root>
					)}
					<Text>Competency Student Self-Assessment, Cross (X) all boxes you considerd Unsatisfactory</Text>
					<CheckboxGroup>
						<SimpleGrid columns={5} spacing={4} gap={2}>
							{competencyOptions.map((option) => (
								<Checkbox.Root key={option} value={option}>
									<Checkbox.HiddenInput />
									<Checkbox.Control />
									<Checkbox.Label>{option}</Checkbox.Label>
								</Checkbox.Root>
							))}
						</SimpleGrid>
					</CheckboxGroup>
				</>
			)}
			{CourseFormMap[course] === "contactLens" && (
				<>
					<Field.Root my={2} colorPalette="gray.950">
						<HStack>
							<Field.Label color="gray.950" w="150px">
								Consulation Type
							</Field.Label>
							<NativeSelect.Root>
								<NativeSelect.Field value={type} onChange={handleChange} placeholder="Select consultation type">
									<option value="1">Contact Lens Initial Assessment (no fit)</option>
									<option value="2">Contact Lens Initial Assessment and Initial Fit</option>
									<option value="3">Contact Lens Delivery</option>
									<option value="4">Contact Lens Aftercare</option>
									<option value="5">Contact Lens Teach</option>
									<option value="6">Other</option>
								</NativeSelect.Field>
								<NativeSelect.Indicator />
							</NativeSelect.Root>
						</HStack>
					</Field.Root>
					{type === "6" && (
						<Field.Root my={2} colorPalette="gray.950">
							<HStack>
								<Field.Label w="60" color="gray.950">
									Please specify
								</Field.Label>
								<Input
									value={otherText}
									onChange={(e) => setOtherText(e.target.value)}
									placeholder="Specify other consultation type"
								/>
							</HStack>
						</Field.Root>
					)}
				</>
			)}
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">Case Summary</Field.Label>
				<Field.HelperText color="gray.950">Must include case analysis, and patient management</Field.HelperText>
				<Textarea placeholder="Click here to enter text" />
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I did well</Field.Label>
				<Textarea placeholder="Click here to enter text" />
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I could improve on</Field.Label>
				<Textarea placeholder="Click here to enter text" />
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">AI Generation</Field.Label>
				<MyButton colorPalette="gray.950" variant="outline">
					Generate AI prompts
				</MyButton>
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
				<Text textStlye="sm">Supervisor: </Text>
				<Text textStyle="sm">Feedback will be provided by your supervisor after submission.</Text>
			</Field.Root>
			<Flex justify="flex-end" gap={2}>
				<HStack spacing={4}>
					{!recording ? (
						<MyButton colorPalette="gray.950" onClick={startRecording}>
							<FaMicrophone />
							Start Recording
						</MyButton>
					) : (
						<MyButton colorPalette="red" onClick={stopRecording}>
							<FaStop />
							Stop Recording
						</MyButton>
					)}
					{audioURL && <audio controls src={audioURL} />}
				</HStack>
				<MyButton onClick={handleSubmit}>Submit Journal</MyButton>
			</Flex>
		</PageLayout>
	)
}
