import { useState, useRef, useEffect } from "react"
import {
	Heading,
	Field,
	HStack,
	Input,
	Text,
	Flex,
	Badge,
	Wrap,
	Box,
	Spinner,
} from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"

import { MyButton } from "../components/Button"
import { MyTextareaField } from "../components/TextareaField"
import { formatDateTime, formatDate } from "../components/Date";
import { formatDateTime, formatDate } from "../components/Date"
import { FaMicrophone, FaStop } from "react-icons/fa"
// import { useLocation } from "react-router-dom"
import { NavLink } from "react-router-dom"
import { useParams } from "react-router"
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

	const [journalDetails, setJournalDetails] = useState(null);
	const courseCode = journalDetails?.course_code

	// Student can edit journal
	const editJornal =
		userRole === "student" ? (
			<Flex justify="space-between" align="center" width="100%">
				<HStack>
					<Field.Label color="gray.950">Course Code: </Field.Label>
					<Text textStyle="sm">{courseCode}</Text>
				</HStack>
				<HStack>
					<MyButton colorPalette="gray.950" variant="solid" as={NavLink} to={`/create/${journalId}`}>
						Edit Journal
					</MyButton>
					<MyButton colorPalette="gray.950" variant="solid" onClick={() => exportDocx(journalId)}>
						Export as .docx
					</MyButton>
				</HStack>
			</Flex>
		) : (
			<Flex justify="space-between" align="center" width="100%">
				<HStack>
					<Field.Label color="gray.950">Course Code: </Field.Label>
					<Text textStyle="sm">{courseCode}</Text>
				</HStack>
				<HStack>
					<MyButton colorPalette="gray.950" variant="solid" onClick={() => exportDocx(journalId)}>
						Export as .docx
					</MyButton>
				</HStack>
			</Flex>
		)

	// Consultation types for course OPTM8512/22
	const pcConsultTypeId = Number(journalDetails?.pc_consult_type_id)
	const [pcConsultTypes, setPcConsultTypes] = useState([]);
	let pcTypeLabel = pcConsultTypes?.find((t) => t.id === pcConsultTypeId)?.label || "Not provided";
	if (pcTypeLabel === "Other") {
		pcTypeLabel = journalDetails?.pc_consult_type_other_text
	}

	// Consultation types for course OPTM8521
	const clConsultTypeId = journalDetails?.cl_type_id
	const [clConsultTypes, setClConsultTypes] = useState([]);
	let clTypeLabel = clConsultTypes?.find((t) => t.id === clConsultTypeId)?.label || "Not provided";
	if (clTypeLabel === "Other") {
		clTypeLabel = journalDetails?.cl_type_other_text
	}

	// Clinics for course OPTM8521
	const clClinicId = journalDetails?.clinic_id
	const [clClinics, setClClinics] = useState([]);
	let clClinicLabel = clClinics?.find((t) => t.id === clClinicId)?.label || "Not provided";
	if (clClinicLabel === "Other") {
		clClinicLabel = journalDetails?.clinic_other_text
	}

	// Different course has different consultation information
	const consultationInfo =
		courseCode === "OPTM8512/22" ? (
			<HStack>
				<Field.Label color="gray.950">Consulation Type: </Field.Label>
				<Text textStyle="sm">{pcTypeLabel}</Text>
			</HStack>
		) : (
			<>
			<HStack>
				<Field.Label color="gray.950">Consulation Type: </Field.Label>
				<Text textStyle="sm">{clTypeLabel}</Text>
			</HStack>
			<HStack>
				<Field.Label color="gray.950">Clinic: </Field.Label>
				<Text textStyle="sm">{clClinicLabel}</Text>
			</HStack>
			</>
		)

	// Diffenrent course has different self-assessment questions
	const selfAssessment =
		courseCode === "OPTM8512/22" ? (
			<>
			<HStack>
				<Field.Label color="gray.950">Unsatisfactory competencies: </Field.Label>
				<Wrap>
					{journalDetails?.pc_competencies_unsat?.length > 0 ? (
						journalDetails.pc_competencies_unsat.map((item) => (
						<Badge key={item.id}>• {item.label}</Badge>
						))
					) : (
						<Text textStyle="sm" color="gray.500">No unsatisfied competencies.</Text>
					)}
				</Wrap>
			</HStack>
			<HStack>
				<Field.Label color="gray.950">Special techniques performed: </Field.Label>
				<Wrap>
					{journalDetails?.pc_special_techniques?.length > 0 ? (
						journalDetails.pc_special_techniques.map((item) => (
						<Badge key={item.id}>• {item.label}</Badge>
						))
					) : (
						<Text textStyle="sm" color="gray.500">No special techniques performed.</Text>
					)}
				</Wrap>
			</HStack>
			<HStack>
				<Field.Label color="gray.950">Patient conditions observed: </Field.Label>
				<Wrap>
					{journalDetails?.pc_patient_conditions?.length > 0 ? (
						journalDetails.pc_patient_conditions.map((item) => (
						<Badge key={item.id}>• {item.label}</Badge>
						))
					) : (
						<Text textStyle="sm" color="gray.500">No conditions observed.</Text>
					)}
				</Wrap>
			</HStack>
			</>
		) : (
			<>
			<HStack>
				<Field.Label color="gray.950">Unsatisfactory competencies: </Field.Label>
				<Wrap>
					{journalDetails?.cl_competencies_unsat?.length > 0 ? (
						journalDetails.cl_competencies_unsat.map((item) => (
						<Badge key={item.id}>• {item.label}</Badge>
						))
					) : (
						<Text textStyle="sm" color="gray.500">No unsatisfied competencies.</Text>
					)}
				</Wrap>
			</HStack>
			<HStack>
				<Field.Label color="gray.950">Contact Lens Types Used: </Field.Label>
				<Wrap>
					{journalDetails?.cl_lens_types?.length > 0 ? (
						journalDetails.cl_lens_types.map((item) => (
						<Badge key={item.id}>• {item.label}</Badge>
						))
					) : (
						<Text textStyle="sm" color="gray.500">No contact lenses used.</Text>
					)}
				</Wrap>
			</HStack>
			</>
		)

	// AI generate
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
	const [feedbackText, setFeedbackText] = useState("");
	const [feedbackList, setFeedbackList] = useState([]);

	const fetchFeedbacks = () => {
		axios
			.get(`${API_URL}/journals/${journalId}/feedback`, {
				headers: {
					Authorization: `Bearer ${localStorage.getItem("token")}`,
				},
			})
			.then((res) => {
				console.log("Feedback list fetched:", res.data);
				setFeedbackList(res.data);
			})
			.catch((err) => {
				console.error("Failed to fetch feedback:", err);
			});
	};

	const handleFeedbackSubmit = () => {
		const newFeedback = {
			"text": feedbackText,
			"rating": 1
		}
		axios.post(`${API_URL}/feedback/journals/${journalId}/feedback`, 
			newFeedback,
			{
				headers: {
					Authorization: `Bearer ${token}`,
					"Content-Type": "application/json",
				},
			}
		)
		.then((res) => {
			console.log("feedbackText =", feedbackText);
			console.log("Feedback submitted:", res.data);
			alert("Feedback submitted successfully!");
			window.location.reload();
		})
		.catch((err) => {
			console.error("Failed to submit feedback:", err);
			alert("Failed to submit feedback.");
		});
	};

	const feedback =
		userRole === "student" ? (
			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
				{feedbackList.length > 0
					// ? feedbackList.map(fb => <Text key={fb.id} textStyle="sm" p={2} borderWidth="1px" borderRadius="md">{fb.text}</Text>)
					? <Text textStyle="sm">It has feedbackList</Text>
					: <Text textStyle="sm">It will be provided by your supervisor after submission.</Text>
				}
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
					{feedbackList.length > 0 ? (
						// feedbackList.map(fb => <Text key={fb.id} textStyle="sm" p={2} borderWidth="1px" borderRadius="md">{fb.text}</Text>)
						<Text textStyle="sm">It has feedbackList</Text>
					) : (
						<MyTextareaField
							helperText="Feedback not yet provided. Please enter your feedback here."
							placeholder="Click here to enter text"
							// value={feedbackText}
							onChange={(value) => setFeedbackText(value)}
						/>
					)}
					{journalDetails?.supervisor_reflection ? (
						<Text textStyle="sm">{journalDetails.supervisor_reflection}</Text>
					) : (
						<Text textStyle="sm">Feedback not yet provided.</Text>
					)}
				</Field.Root>
				<Flex justify="flex-end" gap={2}>
					<HStack spacing={4}>
						{!recording ? (
							<>
							<MyButton onClick={startRecording}>
								<FaMicrophone />
								Start Recording
							</MyButton>
							{audioURL && <audio controls src={audioURL} />}
							{feedbackList.length === 0 && (
								<MyButton colorPalette="gray.950" variant="solid" onClick={handleFeedbackSubmit} isDisabled={!feedbackText.trim()}>
									Submit feedback
								</MyButton>
							)}
							</>
						) : (
							<MyButton colorPalette="red" onClick={stopRecording}>
								<FaStop />
								Stop Recording
							</MyButton>
						)}
						{/* {audioURL && <audio controls src={audioURL} />} */}
					</HStack>
					{/* <MyButton colorPalette="gray.950" variant="solid" onClick={handleFeedbackSubmit}>
						Submit feedback
					</MyButton> */}
				</Flex>
				{/* <Box h="5px" />
				<Flex justify="flex-end" gap={2}>
					<MyButton colorPalette="gray.950" variant="solid" onClick={handleFeedbackSubmit}>
						Submit feedback
					</MyButton>
				</Flex> */}
			</>
		)

	// Fetch journal details
	useEffect(() => {
    axios
        .get(`${API_URL}/journals/${journalId}`, {
            headers: {
                Authorization: `Bearer ${localStorage.getItem("token")}`,
            },
        })
        .then((res) => {
            console.log("Journal details:", res.data);
            setJournalDetails(res.data)
        })
        .catch((error) => {
            console.error("Error fetching journal details:", error);
        });
	}, [journalId]);

	// Fetch consultation information
	useEffect(() => {
	axios
		.get(`${API_URL}/dicts/pc_consult_types`, {
			headers: {
				Authorization: `Bearer ${localStorage.getItem("token")}`,
			},
		})
		.then((res) => {
			console.log("PC Consult Types:", res.data);
			setPcConsultTypes(res.data);
		})
		.catch((err) => {
			console.error("Failed to fetch pc consult types:", err);
		});
	}, []);

	useEffect(() => {
	axios
		.get(`${API_URL}/dicts/cl_types`, {
			headers: {
				Authorization: `Bearer ${localStorage.getItem("token")}`,
			},
		})
		.then((res) => {
			console.log("CL Consult Types:", res.data);
			setClConsultTypes(res.data);
		})
		.catch((err) => {
			console.error("Failed to fetch cl consult types:", err);
		});
	}, []);

	useEffect(() => {
	axios
		.get(`${API_URL}/dicts/clinics`, {
			headers: {
				Authorization: `Bearer ${localStorage.getItem("token")}`,
			},
		})
		.then((res) => {
			console.log("Clinics:", res.data);
			setClClinics(res.data);
		})
		.catch((err) => {
			console.error("Failed to fetch clinics:", err);
		});
	}, []);

	// Fetch feedbacklist
	useEffect(() => {
	axios
		.get(`${API_URL}/feedback/journals/${journalId}/feedback`, {
			headers: {
				Authorization: `Bearer ${localStorage.getItem("token")}`,
			},
		})
		.then((res) => {
			console.log("FeedbackList:", res.data);
			setFeedbackList(res.data);
		})
		.catch((err) => {
			console.error("Failed to fetch feedbackList:", err);
		});
		// fetchFeedbacks();
	}, [journalId]);
	
	// if (!journalDetails || pcConsultTypes.length === 0) {
	// 	return (
	// 		<PageLayout>
	// 			<Heading color="gray.950" size="3xl">
	// 				Loading Journal...
	// 			</Heading>
	// 		</PageLayout>
	// 	);
	// }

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
					<Text textStyle="sm">{journalDetails?.patient_local_id || "Not provided"}</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Patient Initials: </Field.Label>
					<Text textStyle="sm">{journalDetails?.patient_initials || "Not provided"}</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Patient Age: </Field.Label>
					<Text textStyle="sm">{journalDetails?.patient_age_years || "Not provided"}</Text>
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
				{consultationInfo}
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Student Self-Assessment</Field.HelperText>
				{selfAssessment}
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
				<Text textStyle="sm">{journalDetails?.case_summary || "Not provided"}</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I did well</Field.Label>
				<Text textStyle="sm">{journalDetails?.self_eval_good || "Not provided"}</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I could improve on</Field.Label>
				<Text textStyle="sm">{journalDetails?.self_eval_improve || "Not provided"}</Text>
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
				<Text textStyle="sm">Not generated.</Text>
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
