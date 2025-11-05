// import { Heading, Text, Flex } from "@chakra-ui/react"
// import { PageLayout } from "../themes/PageLayout"
// import { MyButton } from "../components/Button"

// export default function Details() {
//   return (
//   <PageLayout>
//     <Heading color="gray.950" size="3xl">Encounter Time</Heading>
//     <Text>Patient Initals</Text>
//     <Text>Patient ID</Text>
//     <Text>Patient Age</Text>
//     <Heading color="gray.950" size="2xl">Reflective Journal</Heading>
//     <Flex justify="space-between">
//       <Heading color="gray.950" size="xl">Personal Reflection</Heading>
//       <MyButton colorPalette="gray.950" variant="solid">Edit</MyButton>
//     </Flex>
//     <Text>This is my reflection...</Text>
//     <Heading color="gray.950" size="xl">AI tips</Heading>
//     <Text>Here are some AI-generated tips...</Text>
//     <Flex justify="space-between">
//       <Heading color="gray.950" size="xl">Feedback</Heading>
//       <MyButton colorPalette="gray.950" variant="solid">View Feedback</MyButton>
//     </Flex>
//     <Text>Supervisor: </Text>
//     <Text>This is the feedback...</Text>
//   </PageLayout>
//   )
// }

{/* <button onClick={() => navigate("/journal-detail", { state: { id: journal.id } })}>
  View Details
</button>

import { useParams } from "react-router-dom";

const location = useLocation();
const { id } = location.state;  */}

import { useState, useRef } from "react"
import { Heading, Field, HStack, NativeSelect, Input, Checkbox, Textarea, For, 
  CheckboxGroup, SimpleGrid, Text, Flex } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { SingleDatepicker } from "chakra-dayzed-datepicker"
import { MyButton } from "../components/Button";
import { FaMicrophone, FaStop } from "react-icons/fa"
import { useData } from "../contexts/DataContext"

export default function Details() {

  // const { id } = useParams();
  // const [journal, setJournal] = useState(null);
  // const [loading, setLoading] = useState(true);
  // const [error, setError] = useState(null);

  // useEffect(() => {
  //   const fetchJournal = async () => {
  //     try {
  //       const response = await fetch(`/api/journals/${id}`); // API request
  //       if (!response.ok) throw new Error("Failed to fetch journal");
  //       const data = await response.json();
  //       setJournal(data);
  //     } catch (err) {
  //       setError(err.message);
  //     } finally {
  //       setLoading(false);
  //     }
  //   };

  //   fetchJournal();
  // }, [id]);

  // if (loading) return <p>Loading...</p>;
  // if (error) return <p style={{ color: "red" }}>{error}</p>;

  const competencyOptions = [
    "History Taking", "Entrance Test", "Refraction", "BV & Accommodation", "Anterior Eye",
    "Posterior Eye", "Intraocular Pressure", "Perimetry", "Ocular Imaging", "Case Analysis",
    "Plan of Action", "Dispensing Advice", "Time Management", "Professionalism", "None"
  ];

  const coursesAvailable = ["OPTM8512/8522", "OPTM8521"];
  const [course, setCourse] = useState(coursesAvailable[0]);
  
  const { courses } = useData();

  const [date, setDate] = useState(new Date());
  const [type, setType] = useState("");
  const [otherText, setOtherText] = useState("");

  const [recording, setRecording] = useState(false)
  const [audioURL, setAudioURL] = useState(null)
  const mediaRecorderRef = useRef(null)
  const chunksRef = useRef([])

  const handleChange = (e) => {
    const value = e.target.value;
    setType(value);
    if (value !== "7") {
      setOtherText("");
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

  return (
    <PageLayout>
      <Heading color="gray.950" size="3xl">Reflective Journal Detail</Heading>
      {/* <HStack spacing={4} >
        <MyButton
          variant={course === coursesAvailable[0] ? "solid" : "outline"}
          onClick={() => setCourse(coursesAvailable[0])}
        >
          {coursesAvailable[0]}
        </MyButton>
        <MyButton
          variant={course === coursesAvailable[1] ? "solid" : "outline"}
          onClick={() => setCourse(coursesAvailable[1])}
        >
          {coursesAvailable[1]}
        </MyButton>
      </HStack> */}
        <Field.Root my={2} colorPalette="gray.950">
          <HStack>
            <Field.Label color="gray.950">Course Code: </Field.Label>
            <Text>4400</Text>
          </HStack>
          <HStack>
            <Field.Label color="gray.950">Submission Time</Field.Label>
            <SingleDatepicker colorPalette="gray.950" name="consultation-date" date={date} onDateChange={setDate} />
          </HStack>
          <HStack>
            <Field.Label color="gray.950">Last Modified Time</Field.Label>
            <SingleDatepicker colorPalette="gray.950" name="consultation-date" date={date} onDateChange={setDate} />
          </HStack>
        </Field.Root>
        <Field.Root my={2} colorPalette="gray.950">
          <Field.HelperText color="gray.950">Patient Information</Field.HelperText>
          <HStack>
            <Field.Label color="gray.950" w="150px">Patient ID</Field.Label>
            {/* <Input placeholder="Enter patient ID number" /> */}
          </HStack>
          <HStack>
            <Field.Label color="gray.950" w="150px">Patient Name</Field.Label>
          </HStack>
          <HStack>
            <Field.Label color="gray.950" w="150px">Patient Age</Field.Label>
          </HStack>
        </Field.Root>
        {course === coursesAvailable[0] && (
          <>
        <Field.Root my={2} colorPalette="gray.950">
          <Field.HelperText color="gray.950">Consulation Information</Field.HelperText>
          <HStack>
            <Field.Label color="gray.950" w="150px">Consulation Date</Field.Label>
          </HStack>
          <HStack>
            <Field.Label color="gray.950" w="150px">Consulation Type</Field.Label>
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
              <Field.Label w="60" color="gray.950">Please specify</Field.Label>
              <Input value={otherText} onChange={(e) => setOtherText(e.target.value)} placeholder="Specify other consultation type" />
            </HStack>
          </Field.Root>
        )}
          <Text>Competency Student Self-Assessment, boxes marked with a cross (X) indicate Unsatisfactory</Text>
          <CheckboxGroup>
            <SimpleGrid columns={5} spacing={4} gap={2} >
              {competencyOptions.map ((option) => (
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
      {course === coursesAvailable[1] && (
          <>
                  <Field.Root my={2} colorPalette="gray.950">
          <HStack>
            <Field.Label color="gray.950" w="150px">Consulation Type</Field.Label>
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
              <Field.Label w="60" color="gray.950">Please specify</Field.Label>
              <Input value={otherText} onChange={(e) => setOtherText(e.target.value)} placeholder="Specify other consultation type" />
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
          <MyButton colorPalette="gray.950" variant="outline">Generate AI prompts</MyButton>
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
          <MyButton colorPalette="gray.950" variant="solid">Submit Journal</MyButton>
        </Flex>
    </PageLayout>
   
  )
}