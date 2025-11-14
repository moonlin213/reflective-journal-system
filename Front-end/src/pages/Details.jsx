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
} from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
// import { SingleDatepicker } from "chakra-dayzed-datepicker"
import { MyButton } from "../components/Button"
import { FaMicrophone, FaStop } from "react-icons/fa"
import { useData } from "../contexts/DataContext"
// import { useLocation } from "react-router-dom"
// import { NavLink } from "react-router-dom"
import { useParams } from "react-router"
import { jwtDecode } from "jwt-decode"
import axios from "axios"

export default function Details() {
	// Get journal id
	const { journalId } = useParams()
	console.log("Journal ID:", journalId)
	const API_URL = import.meta.env.VITE_API_URL
	const journalTempId = "42bc6bac-c6b7-420d-a902-11ee80c0b83f"

	// Get user role
	const token = localStorage.getItem("token")
	let decoded = {}
	if (token) {
		try {
			decoded = jwtDecode(token)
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
				});

				const url = window.URL.createObjectURL(blob);
				const a = document.createElement("a");

				a.href = url;
				a.download = `journal_${id}.docx`;
				a.click();

				window.URL.revokeObjectURL(url);
			})
			.catch((err) => console.error(err));
	};



	// Student can edit journal
	const editJornal =
		userRole === "student" ? (
			<Flex justify="space-between" align="center" width="100%">
				<HStack>
					<Field.Label color="gray.950">Course Code: </Field.Label>
					<Text textStyle="sm">OPTM8512</Text>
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
				<Text textStyle="sm">OPTM8512</Text>
			</HStack>
		)

	// Recording
	const [recording, setRecording] = useState(false)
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
				<Text textStyle="sm">Feedback will be provided by your supervisor after submission.</Text>
			</Field.Root>
		) : (
			<>
				<Field.Root my={2} colorPalette="gray.950">
					<Field.Label color="gray.950">Supervisor Feedback</Field.Label>
					<Text textStyle="sm">Feedback not yet provided.</Text>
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
					<MyButton colorPalette="gray.950" variant="solid">
						Submit Journal
					</MyButton>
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
    console.log("Fetching journal ID:", journalTempId);
    axios
        .get(`${API_URL}/journals/${journalTempId}`, {
            headers: {
                Authorization: `Bearer ${localStorage.getItem("token")}`,
            },
        })
        .then((res) => {
            console.log("Journal details:", res.data);
            // setJournalDetails(res.data)
        })
        .catch((error) => {
            console.error("Error fetching journal details:", error);
        });
	}, [journalTempId]);

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Reflective Journal Detail
			</Heading>
			<Field.Root my={2} colorPalette="gray.950">
				{editJornal}
				<HStack>
					<Field.Label color="gray.950">Submission Time: </Field.Label>
					{/* <SingleDatepicker colorPalette="gray.950" name="consultation-date" date={date} onDateChange={setDate} /> */}
					<Text textStyle="sm">2025-11-06 14:25:00</Text>
				</HStack>
				<HStack>
					<Field.Label color="gray.950">Last Modified Time: </Field.Label>
					<Text textStyle="sm">2025-11-06 14:30:00</Text>
				</HStack>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Patient Information</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950" w="150px">
						Patient ID
					</Field.Label>
				</HStack>
				<HStack>
					<Field.Label color="gray.950" w="150px">
						Patient Name
					</Field.Label>
				</HStack>
				<HStack>
					<Field.Label color="gray.950" w="150px">
						Patient Age
					</Field.Label>
				</HStack>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.HelperText color="gray.950">Consulation Information</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950">Consulation Date: </Field.Label>
					<Text textStyle="sm">2025-11-02</Text>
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
				<Field.HelperText color="gray.950">Self Reflective</Field.HelperText>
				<HStack>
					<Field.Label color="gray.950">Competency Student Self-Assessment: </Field.Label>
					<Wrap>
						<Badge>History Taking</Badge>
						<Badge>Intraocular Pressure</Badge>
						<Badge>Perimetry</Badge>
					</Wrap>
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
				<Field.Label color="gray.950">Case Summary</Field.Label>
				{/* <Field.HelperText color="gray.950">Must include case analysis, and patient management</Field.HelperText> */}
				<Text textStyle="sm">
					Lorem ipsum dolor sit amet, consectetur adipiscing elit. Morbi at dolor nec ex rutrum semper. Praesent
					ultricies purus eget lectus tristique egestas ac in lacus. Nulla eleifend lorem risus, sit amet dictum nisi
					gravida eget. Suspendisse odio sem, scelerisque congue luctus nec, scelerisque ultrices orci. Praesent
					tincidunt, risus ut commodo cursus, ligula orci tristique justo, vitae sollicitudin lacus risus dictum orci.
				</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I did well</Field.Label>
				<Text textStyle="sm">
					Lorem ipsum dolor sit amet, consectetur adipiscing elit. Morbi at dolor nec ex rutrum semper. Praesent
					ultricies purus eget lectus tristique egestas ac in lacus. Nulla eleifend lorem risus, sit amet dictum nisi
					gravida eget. Suspendisse odio sem, scelerisque congue luctus nec, scelerisque ultrices orci. Praesent
					tincidunt, risus ut commodo cursus, ligula orci tristique justo, vitae sollicitudin lacus risus dictum orci.
				</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">What I could improve on</Field.Label>
				<Text textStyle="sm">
					Lorem ipsum dolor sit amet, consectetur adipiscing elit. Morbi at dolor nec ex rutrum semper. Praesent
					ultricies purus eget lectus tristique egestas ac in lacus. Nulla eleifend lorem risus, sit amet dictum nisi
					gravida eget. Suspendisse odio sem, scelerisque congue luctus nec, scelerisque ultrices orci. Praesent
					tincidunt, risus ut commodo cursus, ligula orci tristique justo, vitae sollicitudin lacus risus dictum orci.
				</Text>
				<Box h="5px" />
			</Field.Root>

			<Field.Root my={2} colorPalette="gray.950">
				<Field.Label color="gray.950">AI prompts</Field.Label>
				{/* <MyButton colorPalette="gray.950" variant="outline">Generate AI prompts</MyButton> */}
				{/* <Text textStyle="sm">AI prompts will be provided after generation.</Text> */}
				<Text textStyle="sm">AI prompts is waiting to be generated.</Text>
				<Box h="5px" />
			</Field.Root>

			{feedback}
		</PageLayout>
	)
}
