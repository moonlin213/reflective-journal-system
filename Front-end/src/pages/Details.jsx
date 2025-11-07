import { useState, useRef } from "react"
import { FaMicrophone, FaStop } from "react-icons/fa"
import { Heading, Text, Flex } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { MyButton } from "../components/Button"

export default function Details() {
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

	return (
		<PageLayout>
			<Heading color="gray.950" size="3xl">
				Encounter Time
			</Heading>
			<Text>Patient Initals</Text>
			<Text>Patient ID</Text>
			<Text>Patient Age</Text>
			<Heading color="gray.950" size="2xl">
				Reflective Journal
			</Heading>
			<Flex justify="space-between">
				<Heading color="gray.950" size="xl">
					Personal Reflection
				</Heading>
				<MyButton colorPalette="gray.950" variant="solid">
					Edit
				</MyButton>
			</Flex>
			<Text>This is my reflection...</Text>
			<Heading color="gray.950" size="xl">
				AI tips
			</Heading>
			<Text>Here are some AI-generated tips...</Text>
			<Flex justify="space-between">
				<Heading color="gray.950" size="xl">
					Feedback
				</Heading>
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
			</Flex>
			<Text>Supervisor: </Text>
			<Text>This is the feedback...</Text>
		</PageLayout>
	)
}
