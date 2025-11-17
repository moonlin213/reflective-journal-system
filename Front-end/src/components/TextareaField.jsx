import { Field, Textarea } from "@chakra-ui/react"

export const MyTextareaField = ({ label, helperText, placeholder, onChange, value }) => {
	return (
		<Field.Root my={2} colorPalette="gray.950">
			<Field.Label color="gray.950" fontSize="xl">
				{label}
			</Field.Label>
			<Field.HelperText color="gray.950">{helperText}</Field.HelperText>
			<Textarea autoresize placeholder={placeholder} onChange={(e) => onChange(e.target.value)} />
			<Textarea placeholder={placeholder} value={value} onChange={(e) => onChange(e.target.value)} />
		</Field.Root>
	)
}
