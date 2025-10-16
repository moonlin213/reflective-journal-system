import { useState } from "react"
import { Heading, Field, HStack, NativeSelect, Input, VStack, Checkbox, Textarea } from "@chakra-ui/react"
import { PageLayout } from "../themes/PageLayout"
import { SingleDatepicker } from "chakra-dayzed-datepicker"

export default function Create() {
  const [date, setDate] = useState(new Date());
  const [type, setType] = useState("");
  const [otherText, setOtherText] = useState("");

  const handleChange = (e) => {
    const value = e.target.value;
    setType(value);
    if (value !== "7") {
      setOtherText("");
    }
  }

  return (
    <PageLayout>
        <Heading color="teal" size="3xl">Create Your Journal</Heading>
        <Field.Root my={2} colorPalette="teal">
          <HStack>
            <Field.Label color="teal">Consultation Date</Field.Label>
            <SingleDatepicker colorPalette="teal" name="consultation-date" date={date} onDateChange={setDate} />
          </HStack>
          <Field.HelperText color="teal">Select the date of your consultation.</Field.HelperText>
        </Field.Root>
        <Field.Root my={2} colorPalette="teal">
          <HStack>
            <Field.Label color="teal" w="150px">Patient ID Number</Field.Label>
            <Input placeholder="Enter patient ID number" />
          </HStack>
        </Field.Root>
        <Field.Root my={2} colorPalette="teal">
          <HStack>
            <Field.Label color="teal" w="150px">Consulation Type</Field.Label>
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
          <Field.Root my={2} colorPalette="teal">
            <HStack>
              <Field.Label w="60" color="teal">Please specify</Field.Label>
              <Input value={otherText} onChange={(e) => setOtherText(e.target.value)} placeholder="Specify other consultation type" />
            </HStack>
          </Field.Root>
        )}
        <Field.Root my={2} colorPalette="teal">
          <Field.Label color="teal">Competency Student Self-Assessment, Cross (X) all boxes you
            considerd Unsatisfactory
          </Field.Label>
          <VStack color="teal">
            <HStack>
              <Checkbox.Root value="Patient History">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Patient History</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Entrance Test">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Entrance Test</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Refraction">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Refraction</Checkbox.Label>
              </Checkbox.Root>
            </HStack>
            <HStack>
              <Checkbox.Root value="BV & Accommodation">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>BV & Accommodation</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Anterior Eye">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Anterior Eye</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Posterior Eye">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Posterior Eye</Checkbox.Label>
              </Checkbox.Root>
            </HStack>
            <HStack>
              <Checkbox.Root value="Intraocular Pressure">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Intraocular Pressure</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Perimetry">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Perimetry</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Ocular Imaging">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Ocular Imaging</Checkbox.Label>
              </Checkbox.Root>
            </HStack>
            <HStack>
              <Checkbox.Root value="Case Analysis">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Case Analysis</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Plan of Action">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Plan of Action</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Dispensing Advice">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Dispensing Advice</Checkbox.Label>
              </Checkbox.Root>
            </HStack>
            <HStack>
              <Checkbox.Root value="Time Management">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Time Management</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="Professionalism">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>Professionalism</Checkbox.Label>
              </Checkbox.Root>
              <Checkbox.Root value="None">
                <Checkbox.HiddenInput />
                <Checkbox.Control />
                <Checkbox.Label>None</Checkbox.Label>
              </Checkbox.Root>
            </HStack>
          </VStack>
        </Field.Root>
        <Field.Root my={2} colorPalette="teal">
          <Field.Label color="teal">Case Summary</Field.Label>
          <Field.HelperText color="teal">Must include case analysis, and patient management</Field.HelperText>
          <Textarea placeholder="Click here to enter text" />
        </Field.Root>
        <Field.Root my={2} colorPalette="teal">
          <Field.Label color="teal">What I did well</Field.Label>
          <Textarea placeholder="Click here to enter text" />
        </Field.Root>
        <Field.Root my={2} colorPalette="teal">
          <Field.Label color="teal">What I could improve on</Field.Label>
          <Textarea placeholder="Click here to enter text" />
        </Field.Root>
    </PageLayout>
   
  )
}