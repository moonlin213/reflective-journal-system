// Custom InputField component using Chakra UI with predefined styles

import { Field, Input } from "@chakra-ui/react"

export const MyInputField = ({ label, placeholder, value, onChange, orientation = "vertical" }) => {
	return (
		<Field.Root my={2} colorPalette="grey.950" orientation={orientation}>
			<Field.Label color="grey.950" fontSize="lg">
				{label}
			</Field.Label>
			<Input value={value} onChange={onChange} placeholder={placeholder} />
		</Field.Root>
	)
}
