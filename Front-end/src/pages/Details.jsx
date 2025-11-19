import { useState, useRef, useEffect } from "react"
import {
	Heading,
	Field,
	HStack,
	NativeSelect,
	Input,
	Checkbox,
	Textarea,
	For,
	CheckboxGroup,
	SimpleGrid,
	Text,
	Flex,
	List,
	Badge,
	Wrap,
	Box,
	Spinner,
} from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"

import { MyButton } from "../components/Button"
import { formatDateTime, formatDate } from "../components/Date"
import { FaMicrophone, FaStop } from "react-icons/fa"
import { useAuth } from "../contexts/AuthContext"
import { getPathForRole } from "../utils/routeHelpers"
import { useParams, NavLink } from "react-router"
import { jwtDecode } from "jwt-decode"
import axios from "axios"

export default function Details() {
	// Get journal id
	const { journalId } = useParams()
	console.log("Journal ID:", journalId)
	const API_URL = import.meta.env.VITE_API_URL

	// Get user role
	const { role, token } = useAuth()
	let decoded = {}
	if (token) {
		try {
			decoded = jwtDecode(token)
			// console.log("Decoded token:", decoded);
		} catch (err) {
			console.error("Invalid token", err)
		}
	}
	const userRole = decoded.role || "ABC"
	console.log("UserRole:", userRole)

	// Export journal as docx file
	const exportDocx = (id) => {
		axios
			.get(`${API_URL}/journals/${id}/export/docx`, {
				headers: {
					Authorization: `Bearer ${token}`,
				},
				responseType: "blob",
			})
			.then((res) => {
				const blob = new Blob([res.data], {
					type: "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
				})

				const url = window.URL.createObjectURL(blob)
				const a = document.createElement("a")

				a.href = url
				a.download = `journal_${id}.docx`
				a.click()

				window.URL.revokeObjectURL(url)
			})
			.catch((err) => console.error(err))
	}

	const [journalDetails, setJournalDetails] = useState(null)

	// Student can edit journal
	const editJornal =
		userRole === "student" ? (
			<Flex justify="space-between" align="center" width="100%">
				<HStack>
					<Field.Label color="gray.950">Course Code: </Field.Label>
					<Text textStyle="sm">{journalDetails?.course_code}</Text>
				</HStack>
				<HStack>
					<MyButton colorPalette="gray.950" variant="solid">
						Edit Journal
					</MyButton>
					<MyButton colorPalette="gray.950" variant="solid" onClick={() => exportDocx(journalId)}>
						Export as .docx
					</MyButton>
				</HStack>
			</Flex>
		) : (
			<HStack>
				<Field.Label color="gray.950">Course Code: </Field.Label>
				<Text textStyle="sm">{journalDetails?.course_code}</Text>
			</HStack>
		)

	const [isAILoading, setIsAILoading] = useState(false)
	const [aiSummary, setAiSummary] = useState("")
	const handleAISummary = async (id) => {
		setIsAILoading(true)
		try {
			await axios
				.post(
					`${API_URL}/journals/${id}/summary`,
					{},
					{
						headers: {
							Authorization: `Bearer ${token}`,
							"Content-Type": "application/json",
						},
					}
				)
				.then((res) => {
					console.log("AI summary response:", res.data)
					setAiSummary(res.data.ai_summary)
					// Update journal details with new AI summary
					setJournalDetails((prevDetails) => ({
						...prevDetails,
						ai_summary: res.data.ai_summary,
					}))
				})
		} catch (error) {
			console.error("Error generating AI summary:", error)
		} finally {
			setIsAILoading(false)
		}
	}

	// Recording
	const [recording, setRecording] = useState(null)
	const [audioURL, setAudioURL] = useState(null)
	const mediaRecorderRef = useRef(null)
	const chunksRef = useRef([])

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

	// Supervisor can provide feedback with recording
	const feedback =
		userRole === "student" ? (
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
				{journalDetails?.supervisor_reflection ? (
					<Text textStyle="sm">{journalDetails.supervisor_reflection}</Text>
				) : (
					<Text textStyle="sm">Feedback will be provided by your supervisor after submission.</Text>
				)}
			</Field.Root>
		) : (
			<>
				<Field.Root my={2} colorPalette="gray.950">
					<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
					{journalDetails?.supervisor_reflection ? (
						<Text textStyle="sm">{journalDetails.supervisor_reflection}</Text>
					) : (
						<Text textStyle="sm">Feedback not yet provided.</Text>
					)}
				</Field.Root>
				<Flex justify="flex-end" gap={2}>
					<HStack spacing={4}>
						{!recording ? (
							<MyButton onClick={startRecording}>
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
					<MyButton>Submit Journal</MyButton>
				</Flex>
			</>
		)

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

	// const coursesAvailable = ["OPTM8512/8522", "OPTM8521"];
	// const [course, setCourse] = useState(coursesAvailable[0]);

	// const { courses } = useData();

	// const [date, setDate] = useState(new Date());
	// const [type, setType] = useState("");
	// const [otherText, setOtherText] = useState("");

	useEffect(() => {
		console.log("Fetching journal ID:", journalId)
		axios
			.get(`${API_URL}/journals/${journalId}`, {
				headers: {
					Authorization: `Bearer ${localStorage.getItem("token")}`,
				},
			})
			.then((res) => {
				console.log("Journal details:", res.data)
				setJournalDetails(res.data)
			})
			.catch((error) => {
				console.error("Error fetching journal details:", error)
			})
	}, [journalId])

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Reflective Journal Detail
			</Heading>
			<Field.Root my={2} colorPalette="gray.950">
				{editJornal}
				<HStack>
					<Field.Label color="gray.950">Submission Time: </Field.Label>
					<Text textStyle="sm">{formatDateTime(journalDetails?.submitted_at)}</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Last Modified Time: </Field.Label>
					<Text textStyle="sm">{formatDateTime(journalDetails?.updated_at)}</Text>
				</HStack>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Patient Information</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950">Patient ID: </Field.Label>
					<Text textStyle="sm">{journalDetails?.patient_local_id}</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Patient Initials: </Field.Label>
					<Text textStyle="sm">{journalDetails?.patient_initials}</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Patient Age: </Field.Label>
					<Text textStyle="sm">{journalDetails?.patient_age_years}</Text>
				</HStack>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Consulation Information</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950">Consulation Time: </Field.Label>
					<Text textStyle="sm">
						{formatDate(journalDetails?.consultation_date)}, {journalDetails?.consultation_time}
					</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Consulation Type: </Field.Label>
					<Text textStyle="sm">Laser screening</Text>
					{/* <NativeSelect.Root>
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
            </NativeSelect.Root> */}
				</HStack>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Student Self-Assessment</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950">Unsatisfactory competencies: </Field.Label>
					<Wrap>
						{journalDetails?.pc_competencies_unsat?.length > 0 ? (
							journalDetails.pc_competencies_unsat.map((item) => <Badge key={item.id}>• {item.label}</Badge>)
						) : (
							<Text color="gray.500">No unsatisfied competencies.</Text>
						)}
					</Wrap>
					{/* <Wrap>
						<Badge>History Taking</Badge>
						<Badge>Intraocular Pressure</Badge>
						<Badge>Perimetry</Badge>
					</Wrap> */}
				</HStack>
				<Box h="5px" />
			</Field.Root>

			{/* different course -> different question */}
			{/* {course === coursesAvailable[1] && (
          <>
        <Field.Root my={2} colorPalette="gray.950">
          <HStack>
            <Field.Label color="gray.950" w="150px">Consulation Type</Field.Label>
          </HStack>
        </Field.Root>
          </>
      )} */}

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Student Self-Reflection</Field.HelperText>
				<Field.Label color="gray.950">Case Summary</Field.Label>
				<Text textStyle="sm">{journalDetails?.case_summary}</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I did well</Field.Label>
				<Text textStyle="sm">{journalDetails?.self_eval_good}</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I could improve on</Field.Label>
				<Text textStyle="sm">{journalDetails?.self_eval_improve}</Text>
				<Box h="5px" />
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">AI Summary</Field.Label>
				{isAILoading ? (
					<Flex align="center" gap={2}>
						<Spinner />
						<Text>AI summary is generating, please wait for few seconds...</Text>
						<Spinner />
					</Flex>
				) : (
					<MyButton variant="outline" onClick={() => handleAISummary(journalDetails.id)}>
						Generate AI summary
					</MyButton>
				)}
				{aiSummary && <Text textStyle="sm">{aiSummary}</Text>}
			</Field.Root>
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">AI prompts</Field.Label>
				{/* <MyButton colorPalette="gray.950" variant="outline">Generate AI prompts</MyButton> */}
				{/* <Text textStyle="sm">AI prompts will be provided after generation.</Text> */}
				<Text textStyle="sm">AI prompts is waiting to be generated.</Text>
				<Box h="5px" />
			</Field.Root>
			{feedback}
			<HStack>
				<MyButton as={NavLink} to={getPathForRole(role, token)}>
					Back
				</MyButton>
			</HStack>
		</PageLayout>
	)
}
